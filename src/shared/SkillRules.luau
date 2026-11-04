-- Shared, deterministic tuning. The server owns purchases and active race stats.
local SkillRules = {}
local PRICES = {75, 150, 250}

local function level(value)
	if type(value) ~= "number" or value ~= value or math.abs(value) == math.huge then return 0 end
	return math.clamp(math.floor(value), 0, 3)
end

function SkillRules.Sanitize(levels)
	levels = type(levels) == "table" and levels or {}
	return {Dash = level(levels.Dash), DoubleJump = level(levels.DoubleJump)}
end

function SkillRules.Stats(levels)
	local clean = SkillRules.Sanitize(levels)
	return {dashCooldown = 3 - clean.Dash * 0.1, dashSpeed = 60, dashDuration = 0.16,
		doubleJumpSpeed = 52 + clean.DoubleJump, doubleJumpCooldown = 4}
end

function SkillRules.Key(levels)
	local clean = SkillRules.Sanitize(levels)
	return "D" .. clean.Dash .. "J" .. clean.DoubleJump
end

function SkillRules.UpgradeInfo(levels)
	local clean = SkillRules.Sanitize(levels)
	local stats = SkillRules.Stats(clean)
	local result = {}
	for _, id in {"Dash", "DoubleJump"} do
		local nextLevels = SkillRules.Sanitize(clean)
		nextLevels[id] = math.min(3, clean[id] + 1)
		local nextStats = SkillRules.Stats(nextLevels)
		table.insert(result, {id = id, name = id == "Dash" and "DASH" or "DOUBLE JUMP",
			level = clean[id], maxLevel = 3, price = PRICES[clean[id] + 1] or 0,
			current = id == "Dash" and stats.dashCooldown or stats.doubleJumpSpeed,
			next = id == "Dash" and nextStats.dashCooldown or nextStats.doubleJumpSpeed,
			maxed = clean[id] == 3, unit = id == "Dash" and "s" or "power",
			description = id == "Dash" and "Recover your dash a little sooner." or "A small boost to your second jump."})
	end
	return result
end

function SkillRules.CooldownReady(timestamp, lastUse, cooldown)
	return timestamp - lastUse >= cooldown
end

function SkillRules.CanDash(timestamp, lastUse, cooldown)
	return SkillRules.CooldownReady(timestamp, lastUse, cooldown)
end

function SkillRules.CanDoubleJump(used, grounded, airborneSince, timestamp, verticalSpeed, heightAboveLastGround, lastUse, cooldown)
	-- Character replication can deliver the first airborne sample immediately
	-- before the request. Real ascent is enough evidence even when sample age is
	-- short; the stable-ground rearm and once-per-air flag remain mandatory.
	local rising = type(verticalSpeed) == "number" and verticalSpeed < math.huge and verticalSpeed > 12
	local lifted = type(heightAboveLastGround) == "number" and heightAboveLastGround < math.huge and heightAboveLastGround > 1.5
	return not used and not grounded and airborneSince ~= nil
		and SkillRules.CooldownReady(timestamp, lastUse or -math.huge, cooldown or 4)
		and (timestamp - airborneSince >= 0.06 or rising or lifted)
end

-- Stage credit is ordered; a later landing cannot silently grant skipped sectors.
function SkillRules.NextStage(current, completed, total)
	if type(completed) ~= "number" or completed ~= completed or completed % 1 ~= 0
		or completed < 1 or completed > total or completed ~= current + 1 then return current end
	return completed
end

return table.freeze(SkillRules)
