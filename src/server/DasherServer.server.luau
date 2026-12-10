-- Rush: short forward races, server-approved Dash + Double Jump, persistent bounded upgrades.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local RunService = game:GetService("RunService")
local Lighting = game:GetService("Lighting")
local PhysicsService = game:GetService("PhysicsService")

local shared = ReplicatedStorage:WaitForChild("Dasher")
local Config = require(shared:WaitForChild("Config"))
local SkillRules = require(shared:WaitForChild("SkillRules"))
local RoundClock = require(shared:WaitForChild("RoundClock"))
local ProfileStore = require(script.Parent:WaitForChild("ProfileStore"))
local WeeklyLeaderboard = require(script.Parent:WaitForChild("WeeklyLeaderboard"))
local RoundRules = require(script.Parent:WaitForChild("RoundRules"))
local TowerRules = require(script.Parent:WaitForChild("TowerRules"))
local CourseMotion = require(script.Parent:WaitForChild("CourseMotion"))
local profiles = ProfileStore.new(Config)
local weeklyLeaderboard = WeeklyLeaderboard.new()
profiles.OnSaved = function(player, weekly)
	weeklyLeaderboard:Queue(player, weekly)
end

local remotes = shared:FindFirstChild("Remotes") or Instance.new("Folder")
remotes.Name = "Remotes"
remotes.Parent = shared
local function remote(name)
	local item = remotes:FindFirstChild(name) or Instance.new("RemoteEvent")
	item.Name = name
	item.Parent = remotes
	return item
end
local Action = remote("Action")
local State = remote("State")
local Feedback = remote("Feedback")
local SkillFX = remote("SkillFX")

Players.RespawnTime = 0.45
pcall(function()
	PhysicsService:RegisterCollisionGroup("DasherRacers")
end)
PhysicsService:CollisionGroupSetCollidable("DasherRacers", "DasherRacers", false)

local phase = "Waiting"
local mapId = Config.MapOrder[1]
local roundId = 0
local timeLeft = 0
local multiplier = 1
local phaseClock = RoundClock.New()
local stateSequence = 0
local accelerated = false
local accelerateAt = nil
local accelerationOwner = nil
local finishers = {}
local finishClaims = {}
local lastPlayedRound = {}
local roundEndReason = nil
local finalSprint = false
local roster = {}
local connections = {}
local rateLimits = {}
local activeMap = nil
local startPart = nil
local finishPart = nil
local finishDeck = nil
local finishApproachSide = 1
local gates = {}
local courseStages = {}
local hazards = {}
local boundsPart = nil
local courseMotion = nil
local groundParams = RaycastParams.new()
groundParams.FilterType = Enum.RaycastFilterType.Include
groundParams.RespectCanCollide = true
local stopping = false
local previousMap = nil
local voteOptions, votes = {}, {}
local spectating = {}
local random = Random.new()
local activeSince = 0
local TEST_MODE = RunService:IsStudio() and workspace:GetAttribute("DasherTestMode") == true
local function testDuration(attribute, fallback)
	local value = workspace:GetAttribute(attribute)
	return TEST_MODE and type(value) == "number" and value > 0 and value < 3600 and value or fallback
end
local timings = {
	intermission = testDuration("TowerQAIntermission", TEST_MODE and 2 or Config.Intermission),
	countdown = testDuration("TowerQACountdown", TEST_MODE and 1 or Config.Countdown),
	round = testDuration("TowerQARoundDuration", TEST_MODE and 12 or Config.RoundDuration),
	results = testDuration("TowerQAResultsDuration", TEST_MODE and 2 or Config.ResultsDuration),
}

local function now()
	return workspace:GetServerTimeNow()
end

local function finite(value)
	return type(value) == "number" and value == value and math.abs(value) < math.huge
end

local function finiteVector(value)
	return typeof(value) == "Vector3" and finite(value.X) and finite(value.Y) and finite(value.Z)
end

local function horizontal(vector)
	return Vector3.new(vector.X, 0, vector.Z)
end

local function characterParts(player)
	local character = player.Character
	if not character then
		return nil, nil, nil
	end
	return character, character:FindFirstChild("HumanoidRootPart"), character:FindFirstChildOfClass("Humanoid")
end

local function tell(player, kind, message, extra)
	if player.Parent == Players then
		Feedback:FireClient(player, kind, message, extra)
	end
end

local function announce(message)
	for _, player in Players:GetPlayers() do
		tell(player, "Toast", message)
	end
end

local function rootToFeet(root, humanoid)
	local distance = root.Size.Y * 0.5 + humanoid.HipHeight
	if humanoid.RigType == Enum.HumanoidRigType.R6 then
		local leg = humanoid.Parent and humanoid.Parent:FindFirstChild("Left Leg")
		distance += leg and leg:IsA("BasePart") and leg.Size.Y or 2
	end
	return distance
end

local function lobbyCFrame(player)
	local lobby = workspace:FindFirstChild("Lobby")
	local spawn = lobby and lobby:FindFirstChildWhichIsA("SpawnLocation", true)
	local base = spawn and spawn.CFrame + Vector3.new(0, 4, 0) or CFrame.new(0, 28, 85)
	local offset = (math.abs(player.UserId) % 5 - 2) * 2.2
	local _, root, humanoid = characterParts(player)
	local lift = root and humanoid and math.max(0, rootToFeet(root, humanoid) - 4.1) or 0
	return base * CFrame.new(offset, lift, 0)
end

local function startCFrame(player)
	if not startPart then
		return lobbyCFrame(player)
	end
	local slot = roster[player] and roster[player].spawnSlot or (math.abs(player.UserId) % 10 + 1)
	local marker = activeMap and activeMap:FindFirstChild(string.format("Start%02d", slot), true)
	local base = marker and marker:IsA("BasePart") and marker.CFrame
		or startPart.CFrame * CFrame.new(((slot - 1) % 5 - 2) * 4, 0, slot <= 5 and -4 or 4)
	local _, root, humanoid = characterParts(player)
	local lift = root and humanoid and math.max(0, rootToFeet(root, humanoid) - 3.6) or 0
	return base * CFrame.new(0, lift, 0)
end

local function setCharacterMotion(player, frozen)
	local _, root, humanoid = characterParts(player)
	if humanoid then
		humanoid.UseJumpPower = true
		humanoid.WalkSpeed = frozen and 0 or Config.WalkSpeed
		humanoid.JumpPower = frozen and 0 or Config.JumpPower
		humanoid.AutoRotate = not frozen
	end
	if root then
		root.Anchored = frozen
	end
end

local function teleport(player, target, frozen)
	local character, root, humanoid = characterParts(player)
	if not character or not root or not humanoid or humanoid.Health <= 0 then
		return false
	end
	root.AssemblyLinearVelocity = Vector3.zero
	root.AssemblyAngularVelocity = Vector3.zero
	character:PivotTo(target)
	setCharacterMotion(player, frozen)
	local data = roster[player]
	if data then
		-- The new attempt's first observed position starts a fresh movement segment.
		data.lastWorldPosition = nil
		data.lastSample = now()
		data.teleportAt = now()
		data.teleportPosition = target.Position
		data.graceUntil = now() + 0.55
		data.airOriginY = target.Position.Y
		data.groundedSince = nil
		data.airborneSince = nil
		data.doubleJumpUsed = false
		data.impulsePendingUntil = nil

	end
	return true
end

local function refreshLeaderstats(player)
	local data = profiles:Get(player)
	local stats = player:FindFirstChild("leaderstats")
	if stats and data then
		stats.Coins.Value = data.coins
	end
end

local function altitudeFor(player, record)
	-- Keep the historical field shape for old clients while measuring distance,
	-- never height. Stage landings remain the authority for route completion.
	local length = startPart and finishPart and math.max(1, horizontal(finishPart.Position - startPart.Position).Magnitude) or 1
	local current = record and (record.finished and length or record.currentAltitude or 0) or 0
	return {current = current, peak = record and record.peakAltitude or 0, height = length,
		stage = record and record.gate or 0, totalStages = #gates,
		rewardedStages = profiles:GetStageProgress(player, roundId)}, current / length
end

local function isActive(player, record)
	local _, root, humanoid = characterParts(player)
	return phase == "Racing" and record ~= nil and not record.finished and not record.forfeited
		and root ~= nil and humanoid ~= nil and humanoid.Health > 0
end

local function eligiblePlayers()
	return RoundRules.SelectEntrants(Players:GetPlayers(), lastPlayedRound, Config.MaxRacers or 10, function(player)
		return player:GetAttribute("DasherReady") == true and profiles:IsReady(player)
	end)
end

local function snapshot(player)
	local timestamp = now()
	stateSequence += 1
	local record = roster[player]
	local data = profiles:Get(player)
	local description = Config.Maps[mapId]
	local altitude, progress = altitudeFor(player, record)
	local counts = RoundRules.Tally(voteOptions, votes)
	local choices, racers = {}, {}
	for _, id in voteOptions do
		table.insert(choices, {id = id, name = Config.Maps[id].name, votes = counts[id]})
	end
	for racer, race in roster do
		if racer.Parent == Players and not race.forfeited then
			table.insert(racers, {
				userId = racer.UserId, name = racer.Name, displayName = racer.DisplayName,
				progress = select(2, altitudeFor(racer, race)), stage = race.gate,
				finished = race.finished,
			})
		end
	end
	table.sort(racers, function(a, b)
		return a.progress > b.progress or (a.progress == b.progress and a.userId < b.userId)
	end)
	return {
		phase = phase,
		ready = player:GetAttribute("DasherReady") == true,
		queued = player:GetAttribute("DasherReady") == true and (record == nil or record.finished or record.forfeited),
		enrolled = record ~= nil,
		mapId = mapId,
		mapName = description and description.name or mapId,
		roundId = roundId,
		roundEndReason = roundEndReason,
		finalSprint = finalSprint,
		raceCapacity = Config.MaxRacers or 10,
		timeLeft = RoundClock.Remaining(phaseClock, timestamp),
		serverNow = timestamp,
		phaseStartedAt = phaseClock.phaseStartedAt,
		phaseEndsAt = phaseClock.phaseEndsAt,
		clockRevision = phaseClock.clockRevision,
		stateSequence = stateSequence,
		multiplier = multiplier,
		finishers = finishers,
		racing = phase == "Racing" and record ~= nil and not record.finished and not record.forfeited,
		finished = record ~= nil and record.finished or false,
		forfeited = record ~= nil and record.forfeited or false,
		spectating = spectating[player] == true,
		racers = racers,
		voteOptions = phase == "Intermission" and choices or {},
		myVote = votes[player],
		canAccelerate = false,
		runStartedAt = record and record.runStartedAt or 0,
		coins = data and data.coins or 0,
		owned = data and data.owned or {ice = true},
		equipped = data and data.equipped or "ice",
		titleOwned = data and data.titleOwned or {rookie = true},
		titleEquipped = data and data.titleEquipped or "rookie",
		finishOwned = data and data.finishOwned or {none = true},
		finishEquipped = data and data.finishEquipped or "none",
		progress = progress, altitude = altitude,
		course = {stage = altitude.stage, totalStages = altitude.totalStages, progress = progress, current = altitude.current, length = altitude.height},
		upgrades = {levels = SkillRules.Sanitize(data and data.skills), items = SkillRules.UpgradeInfo(data and data.skills),
			applyNextRun = record ~= nil and not record.finished and not record.forfeited},
		stageRewarded = profiles:GetStageProgress(player, roundId),
		abilities = {
			dashAt = record and math.max(0, record.lastDash) or 0,
			dashReadyAt = record and math.max(0, record.lastDash + record.skillStats.dashCooldown) or 0,
			dashCooldown = record and record.skillStats.dashCooldown or SkillRules.Stats(data and data.skills).dashCooldown,
			dashReady = isActive(player, record) and SkillRules.CanDash(timestamp, record.lastDash, record.skillStats.dashCooldown),
			doubleJumpAt = record and math.max(0, record.lastDoubleJump) or 0,
			doubleJumpReadyAt = record and math.max(0, record.lastDoubleJump + record.skillStats.doubleJumpCooldown) or 0,
			doubleJumpCooldown = record and record.skillStats.doubleJumpCooldown or SkillRules.Stats(data and data.skills).doubleJumpCooldown,
			doubleJumpReady = isActive(player, record) and SkillRules.CanDoubleJump(record.doubleJumpUsed,
				record.groundedSince ~= nil, record.airborneSince, timestamp, nil, nil,
				record.lastDoubleJump, record.skillStats.doubleJumpCooldown),
			doubleJumpUsed = record and record.doubleJumpUsed or false,
			doubleJumpSpeed = record and record.skillStats.doubleJumpSpeed or SkillRules.Stats(data and data.skills).doubleJumpSpeed,
		},
		best = profiles:GetBest(player, mapId, record and record.skillLevels or (data and data.skills)),
		bestLoadout = SkillRules.Key(record and record.skillLevels or (data and data.skills)),
		saveStatus = profiles:GetStatus(player),
		progression = profiles:GetProgression(player),
		leaderboard = weeklyLeaderboard:Snapshot(),
	}
end

local function sendState(player)
	if player.Parent == Players then
		local record = roster[player]
		local altitude, progress = altitudeFor(player, record)
		player:SetAttribute("DasherProgress", progress)
		player:SetAttribute("DasherAltitude", altitude.current)
		player:SetAttribute("DasherStage", altitude.stage)
		player:SetAttribute("DasherFinished", record ~= nil and record.finished or false)
		player:SetAttribute("DasherSpectating", spectating[player] == true)
		State:FireClient(player, snapshot(player))
	end
end

local function broadcastState()
	workspace:SetAttribute("DasherPhase", phase)
	workspace:SetAttribute("DasherMapId", mapId)
	workspace:SetAttribute("DasherRoundId", roundId)
	for _, player in Players:GetPlayers() do
		sendState(player)
	end
end

local function addEntrant(player)
	if phase ~= "Countdown" or player:GetAttribute("DasherReady") ~= true or not profiles:IsReady(player) or roster[player] then
		return
	end
	local connected, occupied = 0, {}
	for entrant, race in roster do
		if entrant.Parent == Players then
			connected += 1
			occupied[race.spawnSlot] = true
		end
	end
	if connected >= (Config.MaxRacers or 10) then return end
	local slot = 1
	while occupied[slot] do slot += 1 end
	local timestamp = now()
	local priorFinish = finishClaims[player.UserId]
	roster[player] = {
		roundId = roundId, gate = priorFinish and #gates or 0, finished = priorFinish ~= nil, forfeited = false,
		spawnSlot = slot,
		finishTime = priorFinish and priorFinish.time or nil,
		runStartedAt = phase == "Racing" and timestamp or 0,
		lastGateAt = timestamp,
		lastReset = -math.huge, resetCount = 0,
		lastSample = timestamp,
		currentAltitude = 0, peakAltitude = 0,
		lastDash = -math.huge, lastDoubleJump = -math.huge, doubleJumpUsed = false,
		skillLevels = SkillRules.Sanitize(profiles:Get(player).skills),
		skillStats = SkillRules.Stats(profiles:Get(player).skills),
	}
	lastPlayedRound[player.UserId] = roundId
	player:SetAttribute("IsRacing", phase == "Racing" and not priorFinish)
	player:SetAttribute("DashAt", 0)
	player:SetAttribute("DoubleJumpAt", 0)
	teleport(player, priorFinish and lobbyCFrame(player) or startCFrame(player), phase == "Countdown" and not priorFinish)
	sendState(player)
end

local function resetRun(player, reason, reasonCode)
	local record = roster[player]
	if phase ~= "Racing" or not record or record.finished or record.forfeited or now() - record.lastReset < 0.45 then
		return
	end
	record.lastReset = now()
	record.gate = 0
	record.lastGateAt = now()
	record.doubleJumpUsed = false
	record.currentAltitude = 0
	record.resetCount += 1
	record.safeSupport = nil
	record.safeOffset = nil
	player:SetAttribute("DasherLastResetReason", reasonCode or "ManualRestart")
	teleport(player, startCFrame(player), false)
	tell(player, "Reset", reason or "Back to the start. You have this.", {reason = reason, reasonCode = reasonCode or "ManualRestart", count = record.resetCount})
	sendState(player)
end

-- Swept boxes preserve gate and hazard detection between physics samples.
local function intersectsBox(part, from, to, padding)
	local a = part.CFrame:PointToObjectSpace(from)
	local b = part.CFrame:PointToObjectSpace(to)
	local direction = b - a
	local extent = part.Size * 0.5 + (typeof(padding) == "Vector3" and padding or Vector3.new(padding, padding, padding))
	local minT, maxT = 0, 1
	for _, axis in {"X", "Y", "Z"} do
		local origin, delta, limit = a[axis], direction[axis], extent[axis]
		if math.abs(delta) < 0.0001 then
			if math.abs(origin) > limit then
				return false
			end
		else
			local entry, leave = (-limit - origin) / delta, (limit - origin) / delta
			if entry > leave then
				entry, leave = leave, entry
			end
			minT = math.max(minT, entry)
			maxT = math.min(maxT, leave)
			if minT > maxT then
				return false
			end
		end
	end
	return true
end

local function creditStages(player, record, completed, quiet)
	local reached = SkillRules.NextStage(record.gate, completed, #gates)
	if reached <= record.gate then return end
	record.gate = reached
	record.lastGateAt = now()
	local coins, xp = 0, 0
	-- Claims live outside the attempt: repeating an earlier sector after a fall
	-- cannot farm coins, XP or quest progress in this round.
	for stage = profiles:GetStageProgress(player, roundId) + 1, reached do
		local awarded, stageCoins, stageXP = profiles:RecordStage(player, roundId, stage, #gates)
		if awarded then coins += stageCoins; xp += stageXP end
	end
	if coins > 0 or xp > 0 then
		refreshLeaderstats(player)
		if not quiet then
			tell(player, "StageCompleted", "Sector " .. reached .. " cleared!", {stage = reached, coins = coins, xp = xp})
		end
	end
	sendState(player)
end

local function finishRun(player)
	local record = roster[player]
	if phase ~= "Racing" or not record or record.finished or record.forfeited or finishClaims[player.UserId]
		or not profiles:IsReady(player) or record.runStartedAt <= 0 or record.gate ~= #gates then
		return
	end
	local elapsed = now() - record.runStartedAt
	local routeLength = (finishPart.Position - startPart.Position).Magnitude
	-- Every section must be completed in order before crossing the line.
	if not TowerRules.CanFinish(phase, record, profiles:IsReady(player), elapsed,
		routeLength / math.max(Config.WalkSpeed, Config.DashSpeed)) then
		-- An early/unready contact cannot award a finish, but it also must not
		-- destroy an otherwise valid attempt. Continue observing the player.
		return
	end
	record.finished = true -- Commit first, before any reward path or remote response.
	record.finishTime = elapsed
	player:SetAttribute("IsRacing", false)
	local rank = #finishers + 1
	local reward = Config.FinishReward + (Config.RankBonuses[rank] or 0)
	local result = {userId = player.UserId, name = player.DisplayName, time = elapsed, coins = reward, rank = rank}
	finishClaims[player.UserId] = result
	table.insert(finishers, result)
	creditStages(player, record, #gates, true)
	profiles:AddCoins(player, reward)
	local xp = profiles:RecordFinish(player, rank)
	if weeklyLeaderboard.sessionOnly then
		weeklyLeaderboard:Queue(player, profiles:Get(player).weekly)
	end
	local personalBest = profiles:SetBest(player, mapId, elapsed, record.skillLevels)
	if rank == 1 then
		accelerationOwner = player
		finalSprint = true
		timeLeft = RoundClock.Cap(phaseClock, now(), Config.FirstFinishGrace or 30)
		announce(player.DisplayName .. " reached the finish! Final sprint: " .. math.ceil(timeLeft) .. " seconds.")
	end
	refreshLeaderstats(player)
	local finishEffect = profiles:Get(player).finishEquipped
	tell(player, "Finish", personalBest and "New personal best!" or "Run complete!", {
		time = elapsed, rank = rank, coins = reward, xp = xp, personalBest = personalBest, finishEffect = finishEffect,
	})
	teleport(player, lobbyCFrame(player), false)
	local _, celebrationRoot = characterParts(player)
	if finishEffect ~= "none" and celebrationRoot then
		SkillFX:FireAllClients("Finish", {userId = player.UserId, position = celebrationRoot.Position, finishEffect = finishEffect})
	end
	broadcastState()
end

local supportOffsets = {
	Vector3.zero, Vector3.new(1, 0, 0), Vector3.new(-1, 0, 0),
	Vector3.new(0, 0, 1), Vector3.new(0, 0, -1),
	Vector3.new(0.707, 0, 0.707), Vector3.new(-0.707, 0, 0.707),
	Vector3.new(0.707, 0, -0.707), Vector3.new(-0.707, 0, -0.707),
}

local function groundSupport(root, humanoid, record, timestamp)
	local verticalSpeed = root.AssemblyLinearVelocity.Y
	if math.abs(verticalSpeed) >= 12 then return nil end
	local feetDistance = rootToFeet(root, humanoid)
	local radius = math.min(0.8, math.max(root.Size.X, root.Size.Z) * 0.4)
	for _, offset in supportOffsets do
		local result = workspace:Raycast(root.Position + offset * radius,
			Vector3.new(0, -feetDistance - 0.55, 0), groundParams)
		if result and TowerRules.GroundContact(result.Distance, feetDistance, result.Normal.Y, verticalSpeed) then
			return result
		end
	end
	if courseMotion and record and timestamp and not humanoid.Jump
		and humanoid:GetState() ~= Enum.HumanoidStateType.Jumping
		and (not record.impulsePendingUntil or timestamp >= record.impulsePendingUntil) then
		return courseMotion:RecentSupport(root.Position, feetDistance, radius, supportOffsets,
			verticalSpeed, math.max(0, timestamp - activeSince))
	end
	return nil
end

local function refreshGround(record, root, humanoid, timestamp, result)
	-- Humanoids can stand with part of their footprint beyond a platform edge.
	-- Center-only rays miss that genuine support and incorrectly expire flight.
	local grounded = result ~= nil
	if record.impulsePendingUntil and timestamp < record.impulsePendingUntil then
		-- Do not mistake the approval's network round-trip for a fresh landing.
		if root.AssemblyLinearVelocity.Y > 15 or root.Position.Y > record.airOriginY + 1.5 then
			record.impulsePendingUntil = nil
		elseif grounded then
			return true, result.Instance
		end
	end
	if grounded then
		record.groundedSince = record.groundedSince or timestamp
		record.airborneSince = nil
		if timestamp - record.groundedSince >= Config.GroundTime then
			record.doubleJumpUsed = false
		end
		record.airOriginY = root.Position.Y
	else
		record.groundedSince = nil
		record.airborneSince = record.airborneSince or timestamp
	end
	return grounded, result and result.Instance or nil
end

local function updateCourseMotion(timestamp)
	if courseMotion then courseMotion:Step(math.max(0, timestamp - activeSince)) end
end

local function correctMovement(player, record, reasonCode)
	local support = record.safeSupport
	local target = support and support.Parent and support.CanCollide and record.safeOffset
		and support.CFrame * record.safeOffset or startCFrame(player)
	-- Only invalid (NaN/infinite) physics uses this recovery path. Ordinary
	-- movement never teleports a player or suppresses stage/finish credit.
	teleport(player, target, false)
	record.movementCorrections = (record.movementCorrections or 0) + 1
	player:SetAttribute("DasherMovementCorrections", record.movementCorrections)
	player:SetAttribute("DasherLastMovementReason", reasonCode)
	tell(player, "MovementCorrected", "Connection correction: returned to your last landing.", {reasonCode = reasonCode, count = record.movementCorrections})
	sendState(player)
end

local function validateRacer(player, record, timestamp)
	local _, root, humanoid = characterParts(player)
	if not root or not humanoid or humanoid.Health <= 0 then
		record.lastWorldPosition = nil
		return
	end
	local position = root.Position
	if not finiteVector(position) or not finiteVector(root.AssemblyLinearVelocity) then
		correctMovement(player, record, "NonFinitePosition")
		return
	end
	local boundPosition = boundsPart and boundsPart.CFrame:PointToObjectSpace(position) or position
	local extent = boundsPart and boundsPart.Size * 0.5 or Vector3.new(70, 300, 70)
	if math.abs(boundPosition.X) > extent.X or math.abs(boundPosition.Z) > extent.Z
		or math.abs(boundPosition.Y) > extent.Y then
		resetRun(player, "Back to the start. Find your next landing.", "CourseBounds")
		return
	end
	if record.graceUntil and timestamp < record.graceUntil then
		return
	end
	-- Automatic speed/flight corrections are deliberately removed. Replicated
	-- movement must not invalidate an ordinary jump, ride, fall or landing.
	-- Authoritative skill cooldowns, contact-based progress, finish eligibility,
	-- hazards, bounds and non-finite physics protection remain active.
	local routePrevious = record.lastWorldPosition or position
	local clearedBeforeSample = record.gate == #gates
	local support = groundSupport(root, humanoid, record, timestamp)
	local grounded, groundPart = refreshGround(record, root, humanoid, timestamp, support)
	local axis = horizontal(finishPart.Position - startPart.Position)
	local length = math.max(1, axis.Magnitude)
	local projected = axis.Magnitude > 0 and horizontal(position - startPart.Position):Dot(axis.Unit) or 0
	local nextGate = gates[math.min(record.gate + 1, #gates)]
	local cap = nextGate and horizontal(nextGate.Position - startPart.Position):Dot(axis.Unit) or length
	local current = math.clamp(projected, 0, record.gate == #gates and length or math.clamp(cap, 0, length))
	record.currentAltitude, record.peakAltitude = current, math.max(record.peakAltitude or 0, current)
	-- The lower-body volume catches ankle-height killbrick borders as well as
	-- torso-height rotating bars; sampling only root/feet points misses the legs.
	local feet = rootToFeet(root, humanoid)
	local rootHalf = root.Size.Y * 0.5
	local bodyOffset = Vector3.new(0, (feet - rootHalf) * 0.5, 0)
	local bodyRadius = math.min(root.Size.X, root.Size.Z) * 0.45
	local bodyPadding = Vector3.new(bodyRadius, (feet + rootHalf) * 0.5, bodyRadius)
	-- A long replicated jump is an arc, not a straight segment through a beam.
	-- Sweep only short neighbouring samples; large bursts require actual contact.
	local shortSweep = horizontal(position - routePrevious).Magnitude <= 3 and math.abs(position.Y - routePrevious.Y) <= 2
	local hazardFrom = shortSweep and routePrevious or position
	for _, hazard in hazards do
		if hazard.Parent and intersectsBox(hazard, hazardFrom - bodyOffset, position - bodyOffset, bodyPadding) then
			resetRun(player, "Back to the start. Watch the hazards.", "HazardContact")
			return
		end
	end
	-- Only a real landing on an authored course surface grants progress. A
	-- jump apex, scenery contact or arbitrary reported altitude grants nothing.
	-- Alternate lanes reconverge at each authored milestone. Future landings
	-- cannot credit skipped sections.
	if grounded and courseStages[groundPart] ~= nil then
		creditStages(player, record, courseStages[groundPart], false)
		-- Static verified landings are rollback anchors. Disappearing/moving
		-- surfaces are intentionally excluded from this recovery history.
		local parentMotion = groundPart.Parent and groundPart.Parent:FindFirstChild("Motion")
		if not parentMotion and groundPart.CanCollide then
			record.safeSupport = groundPart
			record.safeOffset = groundPart.CFrame:ToObjectSpace(root.CFrame)
		end
	end
	record.lastWorldPosition = position
	record.lastSample = timestamp
	if clearedBeforeSample then
		-- A corner landing can arrive from outside the width of the front stripe.
		local landedOnDeck = grounded and groundPart == finishDeck
		if landedOnDeck or TowerRules.CrossedFinishLine(
			finishPart.CFrame:PointToObjectSpace(routePrevious),
			finishPart.CFrame:PointToObjectSpace(position),
			finishApproachSide, finishPart.Size.X * 0.5, -finishPart.Size.Y * 0.5) then
			finishRun(player)
		end
	end
end

local function applyLighting(id)
	local theme = Config.Maps[id]
	if not theme then
		return
	end
	Lighting.ClockTime = theme.clockTime
	Lighting.Ambient = theme.ambient
	Lighting.OutdoorAmbient = theme.outdoorAmbient
	Lighting.FogColor = theme.fogColor
	Lighting.FogStart = theme.fogStart
	Lighting.FogEnd = theme.fogEnd
end

local function applyLobbyLighting()
	local theme = Config.Lobby
	if type(theme) ~= "table" then
		return
	end
	for key, property in {
		clockTime = "ClockTime", ambient = "Ambient", outdoorAmbient = "OutdoorAmbient",
		fogColor = "FogColor", fogStart = "FogStart", fogEnd = "FogEnd",
	} do
		if theme[key] ~= nil then
			Lighting[property] = theme[key]
		end
	end
end

local function loadMap(id)
	local templates = ServerStorage:WaitForChild("Maps")
	local template = templates:FindFirstChild(id)
	if not template then
		warn("[Dasher] Missing map " .. id)
		return false
	end
	local clone = template:Clone()
	local mapStart = clone:FindFirstChild("Start")
	local mapFinish = clone:FindFirstChild("Finish")
	local mapCourse = clone:FindFirstChild("Course")
	local deckModel = mapCourse and mapCourse:FindFirstChild("FinishDeck")
	local deck = deckModel and deckModel:FindFirstChild("Walkable")
	local folder = clone:FindFirstChild("Gates")
	local bounds = clone:FindFirstChild("Bounds")
	if not mapStart or not mapStart:IsA("BasePart") or not mapFinish or not mapFinish:IsA("BasePart")
		or not deck or not deck:IsA("BasePart") or not deck.CanCollide
		or not folder or not bounds or not bounds:IsA("BasePart") then
		clone:Destroy()
		warn("[Dasher] Map contract incomplete for " .. id)
		return false
	end
	if activeMap then
		activeMap:Destroy()
	end
	clone.Name = "ActiveMap"
	clone.Parent = workspace
	activeMap, startPart, finishPart = clone, mapStart, mapFinish
	finishDeck = deck
	finishApproachSide = mapFinish.CFrame:PointToObjectSpace(mapStart.Position).Z >= 0 and 1 or -1
	boundsPart = bounds
	groundParams.FilterDescendantsInstances = {clone}
	gates = {}
	for _, part in folder:GetChildren() do
		if part:IsA("BasePart") then
			table.insert(gates, part)
		end
	end
	table.sort(gates, function(a, b)
		return a.Name < b.Name
	end)
	courseStages = {}
	for _, part in clone:GetDescendants() do
		if part:IsA("BasePart") then
			local marker = part:FindFirstChild("CompletedStage")
			if marker and marker:IsA("IntValue") and marker.Value >= 0 and marker.Value <= #gates then
				courseStages[part] = marker.Value
			end
		end
	end
	hazards = {}
	local hazardFolder = clone:FindFirstChild("Hazards")
	if hazardFolder then
		for _, item in hazardFolder:GetChildren() do
			if item:IsA("BasePart") then
				table.insert(hazards, item)
			elseif item:IsA("Model") then
				local motion, bar = item:FindFirstChild("Motion"), item:FindFirstChild("Bar")
				if motion and motion:IsA("StringValue") and motion.Value == "Spinner"
					and bar and bar:IsA("BasePart") then
					table.insert(hazards, bar)
				end
			end
		end
	end
	courseMotion = CourseMotion.new(clone)
	mapId = id
	applyLighting(id)
	return true
end

local function handleCharacter(player, character)
	local humanoid = character:WaitForChild("Humanoid", 10)
	local root = character:WaitForChild("HumanoidRootPart", 10)
	if not humanoid or not root or player.Parent ~= Players or player.Character ~= character then
		return
	end
	local function groupPart(part)
		if part:IsA("BasePart") then
			part.CollisionGroup = "DasherRacers"
		end
	end
	for _, item in character:GetDescendants() do
		groupPart(item)
	end
	local descendantConnection = character.DescendantAdded:Connect(groupPart)
	character.Destroying:Once(function()
		descendantConnection:Disconnect()
	end)
	setCharacterMotion(player, false)
	humanoid.Died:Once(function()
		local record = roster[player]
		if record and not record.finished and not record.forfeited then
			record.gate = 0
			record.currentAltitude = 0
			record.doubleJumpUsed = false
			record.lastGateAt = now()
		end
	end)
	local record = roster[player]
	if (phase == "Racing" or phase == "Countdown") and record and not record.finished and not record.forfeited then
		record.gate = 0
		record.lastGateAt = now()
		record.safeSupport, record.safeOffset = nil, nil
		teleport(player, startCFrame(player), phase == "Countdown")
		tell(player, "Reset", "Back to the start.")
	else
		teleport(player, lobbyCFrame(player), false)
	end
end

local function playerAdded(player)
	if connections[player] then
		return
	end
	player:SetAttribute("IsRacing", false)
	player:SetAttribute("DasherReady", false)
	player:SetAttribute("EquippedTrail", "ice")
	player:SetAttribute("EquippedTitle", "rookie")
	player:SetAttribute("EquippedFinish", "none")
	player:SetAttribute("DashAt", 0)
	player:SetAttribute("DoubleJumpAt", 0)
	local stats = Instance.new("Folder")
	stats.Name = "leaderstats"
	stats.Parent = player
	local coins = Instance.new("IntValue")
	coins.Name = "Coins"
	coins.Parent = stats
	connections[player] = player.CharacterAdded:Connect(function(character)
		handleCharacter(player, character)
	end)
	if player.Character then
		task.spawn(handleCharacter, player, player.Character)
	end
	task.spawn(function()
		local data, status = profiles:Load(player)
		if player.Parent ~= Players then
			profiles:Release(player)
			return
		end
		player:SetAttribute("EquippedTrail", data.equipped)
		player:SetAttribute("EquippedTitle", data.titleEquipped)
		player:SetAttribute("EquippedFinish", data.finishEquipped)
		refreshLeaderstats(player)
		if status == "saved" or status == "session" then
			weeklyLeaderboard:Queue(player, data.weekly)
		end
		if status == "error" then
			tell(player, "Error", "Saved progress is unavailable. You can play, but this session will not be saved.")
		end
		-- Startup Play is explicit. Joining or reopening a menu never enrolls a racer.
		sendState(player)
	end)
end

local function allowAction(player, action)
	local timestamp = now()
	local limit = rateLimits[player]
	if not limit then
		limit = {tokens = 20, updatedAt = timestamp, actions = {}}
		rateLimits[player] = limit
	end
	limit.tokens = math.min(20, limit.tokens + (timestamp - limit.updatedAt) * 12)
	limit.updatedAt = timestamp
	if limit.tokens < 1 then
		return false
	end
	limit.tokens -= 1
	local interval = 0.25
	if timestamp - (limit.actions[action] or -math.huge) < interval then
		return false
	end
	limit.actions[action] = timestamp
	return true
end

local knownActions = {
	Ready = true, SetReady = true, Restart = true, Accelerate = true, Buy = true, Equip = true,
	BuyTitle = true, EquipTitle = true, BuyFinish = true, EquipFinish = true,
	Vote = true, Spectate = true, ClaimDaily = true, ClaimWeekly = true, ClaimQuest = true,
	Dash = true, DoubleJump = true, BuyUpgrade = true,
}
Action.OnServerEvent:Connect(function(player, action, payload)
	if type(action) ~= "string" or not knownActions[action] then
		return
	end
	-- Stopping a camera mode must work even immediately after entering it or when
	-- the client discovers there are no valid targets. It grants no eligibility,
	-- and an already stopped state performs no work, so repeated exits are inert.
	if action == "Spectate" and payload == false then
		if spectating[player] then
			spectating[player] = false
			sendState(player)
		end
		return
	end
	if not allowAction(player, action) then
		return
	end
	if action == "Ready" then
		sendState(player)
	elseif action == "SetReady" then
		if type(payload) ~= "boolean" then return end
		if not profiles:IsReady(player) then
			tell(player, "Error", "Your progress is still loading. Try Play again in a moment.")
			sendState(player)
			return
		end
		local record = roster[player]
		if not payload and record and not record.finished and not record.forfeited
			and (phase == "Countdown" or phase == "Racing") then
			tell(player, "Error", "Finish this race or choose Spectate before leaving the queue.")
			return
		end
		player:SetAttribute("DasherReady", payload)
		if not payload then votes[player] = nil end
		-- An in-progress countdown/race is never joined halfway through. The next
		-- round's one-shot enrollment keeps the complete intro and shared start.
		sendState(player)
	elseif action == "Dash" or action == "DoubleJump" then
		local record = roster[player]
		local _, root, humanoid = characterParts(player)
		local timestamp = now()
		if not isActive(player, record) or not root or not humanoid or not finiteVector(root.Position)
			or not finiteVector(root.AssemblyLinearVelocity) then return end
		local velocity, direction, duration
		if action == "Dash" then
			local planar = finiteVector(payload) and horizontal(payload) or nil
			-- Finite Vector3 components can still overflow when their length is
			-- calculated. Reject that case before normalization reaches physics.
			if not planar or not finite(planar.Magnitude) or planar.Magnitude < 0.05
				or not SkillRules.CanDash(timestamp, record.lastDash, record.skillStats.dashCooldown) then
				tell(player, "SkillDenied", "Dash is recovering.", {skill = action}) return
			end
			direction = planar.Unit
			duration = record.skillStats.dashDuration
			velocity = direction * record.skillStats.dashSpeed + Vector3.new(0, root.AssemblyLinearVelocity.Y, 0)
			record.lastDash = timestamp
			player:SetAttribute("DashAt", timestamp)
		else
			if not SkillRules.CooldownReady(timestamp, record.lastDoubleJump, record.skillStats.doubleJumpCooldown) then
				tell(player, "SkillDenied", "Double jump is recovering.", {
					skill = action, readyAt = record.lastDoubleJump + record.skillStats.doubleJumpCooldown,
					cooldown = record.skillStats.doubleJumpCooldown,
				}) return
			end
			local support = groundSupport(root, humanoid, record, timestamp)
			local grounded = support ~= nil
			if not grounded and not record.airborneSince then
				record.airborneSince = timestamp
			end
			-- A rising sample can be newer than the request's round trip. Do not
			-- deny a real jump merely because the server observed it <60ms ago.
			local heightAboveLastGround = root.Position.Y - (record.airOriginY or root.Position.Y)
			if not SkillRules.CanDoubleJump(record.doubleJumpUsed, grounded, record.airborneSince, timestamp,
				root.AssemblyLinearVelocity.Y, heightAboveLastGround, record.lastDoubleJump, record.skillStats.doubleJumpCooldown) then
				tell(player, "SkillDenied", "Double jump needs air and a fresh landing.", {skill = action}) return
			end
			record.lastDoubleJump = timestamp
			record.doubleJumpUsed = true
			record.groundedSince = nil
			record.airOriginY = root.Position.Y
			record.impulsePendingUntil = timestamp + 0.5
			local planar = horizontal(root.AssemblyLinearVelocity)
			local maxSpeed = timestamp - record.lastDash <= record.skillStats.dashDuration + 0.75
				and record.skillStats.dashSpeed or Config.WalkSpeed * 1.35
			if planar.Magnitude > maxSpeed then planar = planar.Unit * maxSpeed end
			velocity = planar + Vector3.new(0, record.skillStats.doubleJumpSpeed, 0)
			direction = planar.Magnitude > 0 and planar.Unit or horizontal(root.CFrame.LookVector)
			duration = 0
			player:SetAttribute("DoubleJumpAt", timestamp)
		end
		root.AssemblyLinearVelocity = velocity
		tell(player, action, "", {at = timestamp, velocity = velocity, duration = duration})
		SkillFX:FireAllClients(action, {userId = player.UserId, position = root.Position, at = timestamp, direction = direction})
		sendState(player)
	elseif action == "BuyUpgrade" then
		local ok, message = profiles:BuyUpgrade(player, payload)
		refreshLeaderstats(player)
		if ok then task.spawn(function() profiles:Save(player, false) end) end
		tell(player, ok and "Upgrade" or "Error", message, {id = payload})
		sendState(player)
	elseif action == "Vote" then
		if phase ~= "Intermission" or player:GetAttribute("DasherReady") ~= true or not profiles:IsReady(player) or type(payload) ~= "string"
			or #payload > 32 or not table.find(voteOptions, payload) then
			return
		end
		votes[player] = payload
		broadcastState()
	elseif action == "Spectate" then
		if type(payload) ~= "boolean" then
			return
		end
		if payload and (phase ~= "Racing" or not profiles:IsReady(player)) then
			return
		end
		local record = roster[player]
		if payload and record and not record.finished and not record.forfeited then
			record.forfeited = true
			record.gate = 0
			player:SetAttribute("IsRacing", false)
			teleport(player, lobbyCFrame(player), false)
			tell(player, "Toast", "Spectating until the next race. This run was forfeited.")
		end
		spectating[player] = payload
		sendState(player)
	elseif action == "ClaimDaily" or action == "ClaimWeekly" or action == "ClaimQuest" then
		local ok, message
		if action == "ClaimDaily" then
			ok, message = profiles:ClaimDaily(player)
		elseif action == "ClaimWeekly" then
			ok, message = profiles:ClaimWeekly(player)
		else
			ok, message = profiles:ClaimQuest(player)
		end
		if ok then
			refreshLeaderstats(player)
			task.spawn(function()
				profiles:Save(player, false)
			end)
		end
		tell(player, ok and "Reward" or "Error", message)
		sendState(player)
	elseif action == "Restart" then
		resetRun(player, "Fresh attempt. The clock keeps running.")
	elseif action == "Accelerate" then
		return
	elseif action == "Buy" or action == "Equip" or action == "BuyTitle" or action == "EquipTitle"
		or action == "BuyFinish" or action == "EquipFinish" then
		if type(payload) ~= "string" or #payload > 24 then
			return
		end
		local ok, message
		local category = string.find(action, "Title", 1, true) and "Title"
			or (string.find(action, "Finish", 1, true) and "Finish") or "Trail"
		if string.sub(action, 1, 3) == "Buy" then
			ok, message = profiles:Buy(player, payload, category)
		else
			ok, message = profiles:Equip(player, payload, category)
		end
		if ok then
			player:SetAttribute("Equipped" .. category, payload)
			refreshLeaderstats(player)
			tell(player, "Purchase", message, {id = payload, category = category, coins = profiles:Get(player).coins})
			task.spawn(function() profiles:Save(player, false) end)
		else
			tell(player, "Error", message)
		end
		sendState(player)
	end
end)

Players.PlayerAdded:Connect(playerAdded)
Players.PlayerRemoving:Connect(function(player)
	roster[player] = nil
	votes[player] = nil
	spectating[player] = nil
	rateLimits[player] = nil
	if connections[player] then
		connections[player]:Disconnect()
		connections[player] = nil
	end
	if accelerationOwner == player and not accelerated then
		accelerationOwner = nil
	end
	task.spawn(function()
		profiles:Release(player)
	end)
end)
for _, player in Players:GetPlayers() do
	playerAdded(player)
end

local stateAccumulator = 0
RunService.Heartbeat:Connect(function(dt)
	stateAccumulator += dt
	if phase == "Racing" then
		local timestamp = now()
		updateCourseMotion(timestamp)
		-- A queued jump can leave a narrow landing in less than 0.08 seconds.
		-- Observe it at the physics cadence using the complete validation path,
		-- rather than granting unverified ground credit or extra airborne time.
		for player, record in roster do
			if player.Parent == Players and not record.finished and not record.forfeited then
				validateRacer(player, record, timestamp)
			end
		end
	end
	if stateAccumulator >= 0.25 then
		stateAccumulator = 0
		broadcastState()
	end
end)

task.spawn(function()
	while not stopping do
		task.wait(45)
		for _, player in Players:GetPlayers() do
			task.spawn(function()
				profiles:Save(player, false)
			end)
		end
	end
end)

task.spawn(function()
	while not stopping do
		weeklyLeaderboard:Flush()
		weeklyLeaderboard:Refresh()
		task.wait(45)
	end
end)

local function beginPhaseClock(duration)
	multiplier = 1
	timeLeft = RoundClock.Start(phaseClock, now(), duration, 1)
end

local function waitPhase(duration, alreadyStarted)
	if not alreadyStarted then beginPhaseClock(duration) end
	broadcastState()
	while timeLeft > 0 and not stopping do
		RunService.Heartbeat:Wait()
		timeLeft = RoundClock.Remaining(phaseClock, now())
		if #Players:GetPlayers() == 0 then
			return false
		end
		if phase == "Intermission" and #eligiblePlayers() == 0 then return false end
	end
	return not stopping
end

local function runRounds()
	while not stopping do
		phase = "Waiting"
		beginPhaseClock(0)
		while #eligiblePlayers() == 0 and not stopping do
			task.wait(0.3)
		end
		if stopping then
			break
		end
		phase = "Intermission"
		applyLobbyLighting()
		multiplier = 1
		accelerated, accelerateAt, accelerationOwner = false, nil, nil
		finishers, roster, spectating, votes = {}, {}, {}, {}
		finishClaims = {}
		roundEndReason, finalSprint = nil, false
		voteOptions = RoundRules.ChooseOptions(Config.MapOrder, previousMap, random)
		local lobbyDuration = timings.intermission
		if #voteOptions == 1 then
			lobbyDuration = math.min(lobbyDuration, Config.SingleMapIntermission)
		end
		if not waitPhase(lobbyDuration) then
			continue
		end
		mapId = RoundRules.Resolve(voteOptions, votes, random) or Config.MapOrder[1]
		if not loadMap(mapId) then
			announce("The course is being prepared. Retrying shortly.")
			task.wait(3)
			continue
		end
		previousMap = mapId
		roundId += 1
		profiles:BeginStageRound(roundId)
		phase = "Countdown"
		-- addEntrant sends an individual snapshot. Publish its real deadline
		-- before enrollment so no client starts the intro with a stale zero.
		beginPhaseClock(timings.countdown)
		for _, player in eligiblePlayers() do
			addEntrant(player)
		end
		if not waitPhase(timings.countdown, true) then
			continue
		end
		phase = "Racing"
		activeSince = now()
		timeLeft = RoundClock.Start(phaseClock, activeSince, timings.round, 1)
		for player, record in roster do
			record.runStartedAt = activeSince
			record.lastGateAt = activeSince
			player:SetAttribute("IsRacing", true)
			teleport(player, startCFrame(player), false)
		end
		broadcastState()
		while timeLeft > 0 and not stopping and #Players:GetPlayers() > 0 do
			task.wait(0.05)
			local timestamp = now()
			if accelerateAt and timestamp >= accelerateAt then
				multiplier = Config.SpeedMultiplier
				-- Apply at the announced instant even when a server frame is late.
				RoundClock.SetRate(phaseClock, accelerateAt, multiplier)
				accelerateAt = nil
			end
			timeLeft = RoundClock.Remaining(phaseClock, timestamp)
			local ended, reason = RoundRules.RaceStatus(roster, function(player)
				return player.Parent == Players
			end, timeLeft, timestamp - activeSince)
			if ended then
				roundEndReason = reason
				break
			end
		end
		phase = "Results"
		roundEndReason = roundEndReason or (timeLeft <= 0 and "TimeUp" or "NoRacers")
		spectating = {}
		applyLobbyLighting()
		for player, record in roster do
			if player.Parent == Players and not record.finished and not record.forfeited then
				player:SetAttribute("IsRacing", false)
				teleport(player, lobbyCFrame(player), false)
			end
		end
		waitPhase(timings.results)
	end
end

-- The first lobby visit already has a course ready for its preview.
-- This uses the same active-map slot; the voted tower replaces it at countdown.
loadMap(Config.MapOrder[1])
applyLobbyLighting()
task.spawn(runRounds)
game:BindToClose(function()
	stopping = true
	profiles:Close()
	weeklyLeaderboard:Close()
end)
