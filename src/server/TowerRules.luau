-- Contact and moving-terrain rules. Name retained for the CourseMotion contract.
local TowerRules = {}

function TowerRules.CanFinish(phase, record, profileReady, elapsed, minimumTime)
	return phase == "Racing" and record ~= nil and not record.finished and not record.forfeited
		and profileReady and record.runStartedAt > 0 and elapsed >= minimumTime
end

function TowerRules.GroundContact(distance, feetDistance, normalY, verticalSpeed)
	-- A nearby wall, a surface above the feet, or an airborne crossing is not
	-- support. All inputs come from server raycasts and observed root physics.
	return math.abs(verticalSpeed) < 12 and normalY >= 0.7
		and distance >= feetDistance - 0.55 and distance <= feetDistance + 0.55
end

function TowerRules.CrossedFinishLine(previous, current, approachSide, halfWidth, surfaceY)
	-- In pad-local space Z=0 is the painted centre line. Find where the root
	-- crossed it, even when both replicated samples missed the entire pad.
	local before = previous.Z * approachSide
	local after = current.Z * approachSide
	if before <= 0 or after > 0 then return false end

	local fraction = before / (before - after)
	local x = previous.X + fraction * (current.X - previous.X)
	local y = previous.Y + fraction * (current.Y - previous.Y)
	return math.abs(x) <= halfWidth and y >= surfaceY
end

function TowerRules.ShuttleAlpha(elapsed, period, dwell)
	period = math.max(1, period)
	dwell = math.clamp(dwell, 0, period * 0.45)
	local travel = (period - 2 * dwell) * 0.5
	local t = elapsed % period
	local function ease(value) return value * value * (3 - 2 * value) end
	if t < dwell then return 0 end
	if t < dwell + travel then return ease((t - dwell) / travel) end
	if t < 2 * dwell + travel then return 1 end
	return 1 - ease((t - 2 * dwell - travel) / travel)
end

function TowerRules.BlinkState(elapsed, period, onDuration, warningDuration)
	period = math.max(1, period)
	onDuration = math.clamp(onDuration, 0.25, period - 0.25)
	warningDuration = math.clamp(warningDuration, 0, onDuration)
	local t = elapsed % period
	local solid = t < onDuration
	return solid, solid and t >= onDuration - warningDuration
end

return TowerRules
