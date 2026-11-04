-- One record per player, serialized UpdateAsync writes, and an expiring session lock.
-- Studio always uses memory: enabling Studio API access must never alter live progress.
local DataStoreService = game:GetService("DataStoreService")
local HttpService = game:GetService("HttpService")
local RunService = game:GetService("RunService")

local SkillRules = require(game:GetService("ReplicatedStorage"):WaitForChild("Dasher"):WaitForChild("SkillRules"))

local ProfileStore = {}
ProfileStore.__index = ProfileStore

local SCHEMA = 4
local COURSE_VERSION = 11
local ARCHIVED_SKILL_COURSES = {[9] = true, [10] = true}
local ARCHIVED_SKILL_MAPS = {CrystalRun = true}
local LEGACY_MAPS = {Skyline = true, Neon = true, Grid = true, Foundry = true, Zenith = true, Helix = true, Canopy = true, Reactor = true, Tidal = true, Clockwork = true, Freight = true, Afterimage = true, Scaffold = true, Switchback = true, CrystalRun = true}
local LOCK_SECONDS = 180
local MAX_COINS = 100000000
local MAX_XP = 100000000
local XP_PER_LEVEL = 500
local DAILY_REWARD = 25
local WEEKLY_TARGET = 10
local WEEKLY_REWARD = 80

local function weekKey(timestamp)
	-- Monday 00:00 UTC; Jan 1 1970 was a Thursday.
	return tostring(math.floor((timestamp + 3 * 86400) / (7 * 86400)))
end

local function finite(value)
	return type(value) == "number" and value == value and math.abs(value) < math.huge
end

local function defaultData(courseVersion)
	return {
		version = SCHEMA, courseVersion = courseVersion or COURSE_VERSION,
		coins = 0, owned = {ice = true}, equipped = "ice", best = {}, legacyBest = {},
		skills = {Dash = 0, DoubleJump = 0}, skillBest = {}, legacySkillBest = {},
		titleOwned = {rookie = true}, titleEquipped = "rookie",
		finishOwned = {none = true}, finishEquipped = "none",
		xp = 0, dailyDay = -1,
		dailyQuest = {day = math.floor(os.time() / 86400), sectors = 0, claimed = false},
		weekly = {key = weekKey(os.time()), finishes = 0, score = 0, claimed = false},
	}
end

function ProfileStore.new(config)
	local self = setmetatable({}, ProfileStore)
	self.records = {}
	self.cosmetics = {}
	self.titles = {}
	self.finishes = {}
	self.dailyQuests = config.DailyQuests or {{id = "warmup", label = "Clear 6 sectors", target = 6, reward = 12}}
	self.mapIds = {}
	self.sessionId = (game.JobId ~= "" and game.JobId or "studio") .. ":" .. HttpService:GenerateGUID(false)
	self.sessionOnly = RunService:IsStudio() or game.GameId == 0
	self.closing = false
	self.courseVersion = config.CourseVersion or COURSE_VERSION
	self.xpPerLevel = config.XPPerLevel or XP_PER_LEVEL
	self.xpPerFinish = config.XPPerFinish or 100
	self.xpWinBonus = config.XPWinBonus or 50
	self.dailyReward = config.DailyReward or DAILY_REWARD
	self.weeklyTarget = config.WeeklyFinishTarget or WEEKLY_TARGET
	self.weeklyReward = config.WeeklyReward or WEEKLY_REWARD
	self.stageReward = config.StageReward or 3
	self.stageXP = config.StageXP or 25
	self.stageRound = nil
	self.stageClaims = {} -- UserId keys survive disconnect/rejoin within this server round.
	for _, cosmetic in config.Cosmetics do
		self.cosmetics[cosmetic.id] = cosmetic
	end
	for _, title in config.Titles or {} do self.titles[title.id] = title end
	for _, finish in config.Finishes or {} do self.finishes[finish.id] = finish end
	for _, id in config.MapOrder do
		self.mapIds[id] = true
	end
	if not self.sessionOnly then
		local ok, store = pcall(function()
			return DataStoreService:GetDataStore("DasherProfiles_v1")
		end)
		if ok then
			self.store = store
		else
			warn("[Dasher] Persistent storage unavailable; existing data will not be overwritten.")
		end
	end
	return self
end

function ProfileStore:_sanitize(raw)
	local data = defaultData(self.courseVersion)
	if type(raw) ~= "table" then
		return data
	end
	data.skills = SkillRules.Sanitize(raw.skills)
	if finite(raw.coins) then
		data.coins = math.clamp(math.floor(raw.coins), 0, MAX_COINS)
	end
	if type(raw.owned) == "table" then
		for id in self.cosmetics do
			if raw.owned[id] == true then
				data.owned[id] = true
			end
		end
	end
	if type(raw.equipped) == "string" and data.owned[raw.equipped] then
		data.equipped = raw.equipped
	end
	for _, category in {{catalog = self.titles, owned = "titleOwned", equipped = "titleEquipped"},
		{catalog = self.finishes, owned = "finishOwned", equipped = "finishEquipped"}} do
		local owned = raw[category.owned]
		if type(owned) == "table" then
			for id in category.catalog do
				if owned[id] == true then data[category.owned][id] = true end
			end
		end
		local equipped = raw[category.equipped]
		if type(equipped) == "string" and category.catalog[equipped] and data[category.owned][equipped] then
			data[category.equipped] = equipped
		end
	end
	local oldCourses = raw.courseVersion ~= self.courseVersion
	-- Preserve the retired horizontal courses as history when changing map IDs.
	-- A fixed allowlist keeps arbitrary saved keys out of the profile.
	for id in LEGACY_MAPS do
		local time = type(raw.best) == "table" and raw.best[id]
		if oldCourses and finite(time) and time > 0 and time < 3600 then
			data.legacyBest[id] = time
		end
		local legacy = type(raw.legacyBest) == "table" and raw.legacyBest[id]
		if data.legacyBest[id] == nil and finite(legacy) and legacy > 0 and legacy < 3600 then
			data.legacyBest[id] = legacy
		end
	end
	if type(raw.best) == "table" then
		for id in self.mapIds do
			local time = raw.best[id]
			if finite(time) and time > 0 and time < 3600 then
				if oldCourses then
					data.legacyBest[id] = time
				else
					data.best[id] = time
				end
			end
		end
	end
	if type(raw.legacyBest) == "table" then
		for id in self.mapIds do
			local time = raw.legacyBest[id]
			if data.legacyBest[id] == nil and finite(time) and time > 0 and time < 3600 then
				data.legacyBest[id] = time
			end
		end
	end
	if not oldCourses and type(raw.skillBest) == "table" then
		for id in self.mapIds do
			local saved = raw.skillBest[id]
			if type(saved) == "table" then
				local times = {}
				for dash = 0, 3 do for jump = 0, 3 do
					local key = SkillRules.Key({Dash = dash, DoubleJump = jump})
					local seconds = saved[key]
					if finite(seconds) and seconds > 0 and seconds < 3600 then times[key] = seconds end
				end end
				data.skillBest[id] = times
			end
		end
	end
	-- Keep the retired route's loadout-separated history without allowing old
	-- records to compete on the new geometry. Course IDs and loadouts are bounded.
	for version in ARCHIVED_SKILL_COURSES do
		local versionKey = tostring(version)
		local archived = type(raw.legacySkillBest) == "table" and raw.legacySkillBest[versionKey]
		local retiring = oldCourses and raw.courseVersion == version and raw.skillBest
		local maps = {}
		for id in ARCHIVED_SKILL_MAPS do
			local times = {}
			for dash = 0, 3 do for jump = 0, 3 do
				local key = SkillRules.Key({Dash = dash, DoubleJump = jump})
				for _, source in {archived or false, retiring or false} do
					local mapTimes = type(source) == "table" and source[id]
					local seconds = type(mapTimes) == "table" and mapTimes[key]
					if finite(seconds) and seconds > 0 and seconds < 3600 then
						times[key] = math.min(times[key] or seconds, seconds)
					end
				end
			end end
			if next(times) then maps[id] = times end
		end
		if next(maps) then data.legacySkillBest[versionKey] = maps end
	end
	if finite(raw.xp) then
		data.xp = math.clamp(math.floor(raw.xp), 0, MAX_XP)
	end
	if finite(raw.dailyDay) then
		data.dailyDay = math.clamp(math.floor(raw.dailyDay), -1, math.floor(os.time() / 86400))
	end
	if type(raw.dailyQuest) == "table" and raw.dailyQuest.day == data.dailyQuest.day then
		if finite(raw.dailyQuest.sectors) then
			data.dailyQuest.sectors = math.clamp(math.floor(raw.dailyQuest.sectors), 0, MAX_XP)
		end
		data.dailyQuest.claimed = raw.dailyQuest.claimed == true
	end
	if type(raw.weekly) == "table" and raw.weekly.key == data.weekly.key then
		for _, field in {"finishes", "score"} do
			if finite(raw.weekly[field]) then
				data.weekly[field] = math.clamp(math.floor(raw.weekly[field]), 0, MAX_XP)
			end
		end
		data.weekly.claimed = raw.weekly.claimed == true
	end
	return data
end

function ProfileStore:Load(player)
	local record = {
		data = defaultData(self.courseVersion), status = "loading", writable = false,
		busy = true, ready = false, closing = false, revision = 0,
		lockId = self.sessionId .. ":" .. HttpService:GenerateGUID(false),
	}
	self.records[player] = record
	if self.sessionOnly or not self.store then
		record.status = self.sessionOnly and "session" or "error"
		record.busy = false
		record.ready = true
		return record.data, record.status
	end
	local key = "player_" .. tostring(player.UserId)
	for attempt = 1, 3 do
		local conflict = false
		local unsupported = false
		local ok, result = pcall(function()
			return self.store:UpdateAsync(key, function(old)
				-- An unknown schema is left untouched rather than replaced by defaults.
				if old ~= nil and (type(old) ~= "table" or (old.version ~= 1 and old.version ~= 2 and old.version ~= 3 and old.version ~= SCHEMA)) then
					unsupported = true
					return nil
				end
				local lock = old and old.session
				if type(lock) == "table" and lock.id ~= record.lockId
					and finite(lock.updatedAt) and os.time() - lock.updatedAt < LOCK_SECONDS then
					conflict = true
					return nil
				end
				local data = self:_sanitize(old)
				data.session = {id = record.lockId, updatedAt = os.time()}
				return data
			end)
		end)
		if ok and result and result.session and result.session.id == record.lockId then
			record.data = self:_sanitize(result)
			record.status = "saved"
			record.writable = true
			break
		end
		if unsupported then
			warn("[Dasher] Unsupported profile schema for " .. player.UserId .. "; leaving saved data untouched.")
			break
		end
		if attempt < 3 and not self.closing then
			task.wait((conflict and 2 or 0.6) * attempt + math.random() * 0.3)
		end
	end
	if not record.writable then
		record.status = "error"
		warn("[Dasher] Profile load failed/locked for " .. player.UserId .. "; session data cannot overwrite storage.")
	end
	-- Never swap these defaults into persistent storage after a failed read.
	record.ready = true
	record.busy = false
	return record.data, record.status
end

function ProfileStore:Get(player)
	local record = self.records[player]
	return record and record.data or nil
end

function ProfileStore:IsReady(player)
	local record = self.records[player]
	return record ~= nil and record.ready and not record.closing
end

function ProfileStore:GetStatus(player)
	local record = self.records[player]
	return record and record.status or "loading"
end

function ProfileStore:AddCoins(player, amount)
	local record = self.records[player]
	if not self:IsReady(player) or not finite(amount) or amount < 0 then
		return false
	end
	record.data.coins = math.clamp(record.data.coins + math.floor(amount), 0, MAX_COINS)
	record.revision += 1
	return true
end

function ProfileStore:_catalog(category)
	if category == nil or category == "Trail" then return self.cosmetics, "owned", "equipped", "trail" end
	if category == "Title" then return self.titles, "titleOwned", "titleEquipped", "title" end
	if category == "Finish" then return self.finishes, "finishOwned", "finishEquipped", "celebration" end
	return nil
end

function ProfileStore:Buy(player, id, category)
	local record = self.records[player]
	local catalog, ownedField, equipField, kind = self:_catalog(category)
	local item = catalog and type(id) == "string" and catalog[id]
	if not self:IsReady(player) or not item or not finite(item.price) or item.price < 0 or item.price % 1 ~= 0 then
		return false, "That item is unavailable."
	end
	if record.data[ownedField][id] then
		return false, "You already own this " .. kind .. "."
	end
	if record.data.coins < item.price then
		return false, "Not enough coins yet. Finish a race to earn more."
	end
	-- No yields between debit and grant: this is one in-memory transaction.
	record.data.coins -= item.price
	record.data[ownedField][id] = true
	record.data[equipField] = id
	record.revision += 1
	return true, item.name .. " unlocked."
end

function ProfileStore:Equip(player, id, category)
	local record = self.records[player]
	local catalog, ownedField, equipField = self:_catalog(category)
	local item = catalog and type(id) == "string" and catalog[id]
	if not self:IsReady(player) or not item or not record.data[ownedField][id] then
		return false, "Unlock this item before equipping it."
	end
	record.data[equipField] = id
	record.revision += 1
	return true, item.name .. " equipped."
end

function ProfileStore:BuyUpgrade(player, id)
	local record = self.records[player]
	if not self:IsReady(player) or (id ~= "Dash" and id ~= "DoubleJump") then
		return false, "That upgrade is unavailable."
	end
	local item
	for _, entry in SkillRules.UpgradeInfo(record.data.skills) do
		if entry.id == id then item = entry break end
	end
	if not item or item.maxed then return false, "This skill is already fully upgraded." end
	if record.data.coins < item.price then return false, "Not enough coins for this upgrade." end
	-- Debit and level grant contain no yield and always buy the next server level.
	record.data.coins -= item.price
	record.data.skills[id] = item.level + 1
	record.revision += 1
	return true, item.name .. " upgraded. Applies to your next race."
end

function ProfileStore:GetBest(player, mapId, levels)
	local data = self:Get(player)
	if not data then return nil end
	local times = data.skillBest[mapId]
	local key = SkillRules.Key(levels)
	return (times and times[key]) or (key == "D0J0" and data.best[mapId] or nil)
end

function ProfileStore:SetBest(player, mapId, seconds, levels)
	local record = self.records[player]
	if not self:IsReady(player) or not self.mapIds[mapId] or not finite(seconds) or seconds <= 0 or seconds >= 3600 then
		return false
	end
	local key = SkillRules.Key(levels)
	local previous = self:GetBest(player, mapId, levels)
	if not previous or seconds < previous then
		record.data.skillBest[mapId] = record.data.skillBest[mapId] or {}
		record.data.skillBest[mapId][key] = seconds
		if key == "D0J0" then record.data.best[mapId] = seconds end
		record.revision += 1
		return true
	end
	return false
end

function ProfileStore:_currentWeek(record)
	local key = weekKey(os.time())
	if record.data.weekly.key ~= key then
		record.data.weekly = {key = key, finishes = 0, score = 0, claimed = false}
		record.revision += 1
	end
	return record.data.weekly
end

function ProfileStore:_currentQuest(record)
	local day = math.floor(os.time() / 86400)
	if record.data.dailyQuest.day ~= day then
		record.data.dailyQuest = {day = day, sectors = 0, claimed = false}
		record.revision += 1
	end
	local quest = self.dailyQuests[day % #self.dailyQuests + 1]
	return record.data.dailyQuest, quest
end

function ProfileStore:GetProgression(player)
	local record = self.records[player]
	if not record or not record.ready then
		return nil
	end
	local weekly = self:_currentWeek(record)
	local dailyQuest, quest = self:_currentQuest(record)
	local xp = record.data.xp
	local perLevel = self.xpPerLevel
	return {
		xp = xp, level = 1 + math.floor(xp / perLevel), xpIntoLevel = xp % perLevel,
		xpPerLevel = perLevel, xpToNext = perLevel - xp % perLevel,
		dailyAvailable = record.data.dailyDay < math.floor(os.time() / 86400), dailyReward = self.dailyReward,
		weeklyProgress = weekly.finishes, weeklyTarget = self.weeklyTarget, weeklyClaimed = weekly.claimed,
		weeklyReward = self.weeklyReward, weeklyKey = weekly.key, weeklyScore = weekly.score,
		dailyQuest = {id = quest.id, label = quest.label, progress = math.min(quest.target, dailyQuest.sectors),
			target = quest.target, reward = quest.reward, claimed = dailyQuest.claimed, resetAt = (dailyQuest.day + 1) * 86400},
	}
end

function ProfileStore:RecordFinish(player, rank)
	local record = self.records[player]
	if not self:IsReady(player) then
		return 0
	end
	local gained = self.xpPerFinish + (rank == 1 and self.xpWinBonus or 0)
	local weekly = self:_currentWeek(record)
	weekly.finishes = math.min(MAX_XP, weekly.finishes + 1)
	weekly.score = math.min(MAX_XP, weekly.score + gained)
	record.data.xp = math.min(MAX_XP, record.data.xp + gained)
	record.revision += 1
	return gained
end

function ProfileStore:BeginStageRound(roundToken)
	if not finite(roundToken) or roundToken < 1 or roundToken % 1 ~= 0
		or (self.stageRound ~= nil and roundToken <= self.stageRound) then
		return false
	end
	self.stageRound, self.stageClaims = roundToken, {}
	return true
end

function ProfileStore:GetStageProgress(player, roundToken)
	return roundToken == self.stageRound and (self.stageClaims[player.UserId] or 0) or 0
end

function ProfileStore:RecordStage(player, roundToken, stage, totalStages)
	if not self:IsReady(player) or roundToken ~= self.stageRound
		or not finite(stage) or stage % 1 ~= 0 or not finite(totalStages)
		or totalStages % 1 ~= 0 or totalStages < 1 or totalStages > 100
		or stage < 1 or stage > totalStages or stage ~= (self.stageClaims[player.UserId] or 0) + 1 then
		return false, 0, 0
	end
	local record = self.records[player]
	-- Claim, coin credit and XP credit form one yield-free server transaction.
	-- This ledger is separate from attempt gates, so restarts cannot farm rewards.
	self.stageClaims[player.UserId] = stage
	record.data.coins = math.clamp(record.data.coins + self.stageReward, 0, MAX_COINS)
	record.data.xp = math.clamp(record.data.xp + self.stageXP, 0, MAX_XP)
	local dailyQuest = self:_currentQuest(record)
	dailyQuest.sectors = math.min(MAX_XP, dailyQuest.sectors + 1)
	record.revision += 1
	return true, self.stageReward, self.stageXP
end

function ProfileStore:ClaimDaily(player)
	local record = self.records[player]
	if not self:IsReady(player) then
		return false, "Progress is still loading."
	end
	local day = math.floor(os.time() / 86400)
	if record.data.dailyDay >= day then
		return false, "Today's reward has already been claimed."
	end
	-- Mark and credit without a yield so simultaneous requests cannot double claim.
	record.data.dailyDay = day
	self:AddCoins(player, self.dailyReward)
	return true, "+" .. self.dailyReward .. " coins. Come back tomorrow UTC!"
end

function ProfileStore:ClaimWeekly(player)
	local record = self.records[player]
	if not self:IsReady(player) then
		return false, "Progress is still loading."
	end
	local weekly = self:_currentWeek(record)
	if weekly.claimed then
		return false, "This week's reward has already been claimed."
	end
	if weekly.finishes < self.weeklyTarget then
		return false, "Finish " .. self.weeklyTarget .. " races this week to claim this reward."
	end
	weekly.claimed = true
	self:AddCoins(player, self.weeklyReward)
	return true, "+" .. self.weeklyReward .. " coins. Weekly challenge complete!"
end

function ProfileStore:ClaimQuest(player)
	if not self:IsReady(player) then return false, "Progress is still loading." end
	local record = self.records[player]
	local dailyQuest, quest = self:_currentQuest(record)
	if dailyQuest.claimed then return false, "Today's challenge has already been claimed." end
	if dailyQuest.sectors < quest.target then return false, quest.label .. " to claim this reward." end
	-- The durable claim flag and balance change cannot interleave with another request.
	dailyQuest.claimed = true
	self:AddCoins(player, quest.reward)
	return true, "+" .. quest.reward .. " coins. Daily challenge complete!"
end

function ProfileStore:Save(player, release)
	local record = self.records[player]
	if not record or not record.ready or not record.writable or record.busy then
		return false
	end
	record.busy = true
	local snapshot = self:_sanitize(record.data)
	local key = "player_" .. tostring(player.UserId)
	local succeeded = false
	local lostLock = false
	for attempt = 1, 3 do
		local wrote = false
		local ok = pcall(function()
			self.store:UpdateAsync(key, function(old)
				if type(old) ~= "table" or old.version ~= SCHEMA
					or type(old.session) ~= "table" or old.session.id ~= record.lockId then
					lostLock = true
					return nil
				end
				local output = self:_sanitize(snapshot)
				if not release then
					output.session = {id = record.lockId, updatedAt = os.time()}
				end
				wrote = true
				return output
			end)
		end)
		if ok and wrote and not lostLock then
			succeeded = true
			break
		end
		if lostLock then
			record.writable = false
			break
		end
		if attempt < 3 then
			task.wait(0.5 * attempt + math.random() * 0.2)
		end
	end
	record.status = succeeded and "saved" or "error"
	if succeeded and release then
		record.writable = false
	end
	record.busy = false
	if succeeded and self.OnSaved then
		-- Consumers get the exact committed weekly total, never a newer unsaved value.
		self.OnSaved(player, table.clone(snapshot.weekly))
	end
	if not succeeded then
		warn("[Dasher] Could not save " .. player.UserId .. (lostLock and " (session ownership changed)." or ". Will retry on the next save."))
	end
	return succeeded
end

function ProfileStore:Release(player)
	local record = self.records[player]
	if not record or record.releasing then
		return
	end
	record.releasing = true
	record.closing = true
	local deadline = os.clock() + 23
	while record.busy and os.clock() < deadline do
		task.wait(0.05)
	end
	if not record.busy then
		self:Save(player, true)
		self.records[player] = nil
	else
		-- A load may complete after disconnect; still release its lock when it settles.
		task.spawn(function()
			while record.busy do
				task.wait(0.1)
			end
			self:Save(player, true)
			self.records[player] = nil
		end)
	end
end

function ProfileStore:Close()
	self.closing = true
	for player in self.records do
		task.spawn(function()
			self:Release(player)
		end)
	end
	local deadline = os.clock() + 27
	while next(self.records) ~= nil and os.clock() < deadline do
		task.wait(0.05)
	end
end

return ProfileStore
