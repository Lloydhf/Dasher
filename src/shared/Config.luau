-- Shared presentation and tuning. Rewards and eligibility are enforced on the server.
local Config = {}
Config.Version = "0.11.4-rush"
Config.CourseVersion = 11 -- New routes archive previous times; coins and unlocks survive.
Config.WalkSpeed = 20
Config.JumpPower = 52
Config.DashSpeed = 60
Config.DashDuration = 0.16
Config.DashCooldown = 3
Config.DoubleJumpSpeed = 52
Config.DoubleJumpCooldown = 4
Config.GroundTime = 0.12
Config.RoundDuration = 90
Config.FirstFinishGrace = 30
Config.MaxRacers = 10
Config.Intermission = 10
Config.SingleMapIntermission = 5
Config.Countdown = 3
Config.ResultsDuration = 5
Config.SpeedMultiplier = 1.5
Config.FinishReward = 14
Config.RankBonuses = {6, 3, 1}
Config.StageReward = 3
Config.StageXP = 25
Config.XPPerFinish = 100
Config.XPWinBonus = 50
Config.XPPerLevel = 500
Config.DailyReward = 25
Config.WeeklyFinishTarget = 10
Config.WeeklyReward = 80
Config.MapOrder = {"CrystalRun"}
Config.Lobby = {clockTime = 14.2, ambient = Color3.fromRGB(127, 139, 151),
    outdoorAmbient = Color3.fromRGB(157, 173, 185), fogColor = Color3.fromRGB(207, 224, 233), fogStart = 400, fogEnd = 1800}
-- One fully authored short race; further courses can reuse this contract.
Config.Maps = {
    CrystalRun = {name = "CRYSTAL RUN", subtitle = "Dash through the canyon. Double jump the crystal caves. Choose your line.",
        accent = Color3.fromRGB(107, 224, 209), clockTime = 14.2,
        ambient = Color3.fromRGB(132, 152, 157), outdoorAmbient = Color3.fromRGB(171, 194, 184),
        fogColor = Color3.fromRGB(186, 219, 221), fogStart = 600, fogEnd = 2100},
}
Config.Cosmetics = {
	{id = "ice", particleStyle = "crystal", name = "ION", price = 0, color = Color3.fromRGB(98, 224, 234)},
	{id = "solar", particleStyle = "glow", name = "SOLAR", price = 120, color = Color3.fromRGB(255, 193, 91)},
	{id = "orchid", particleStyle = "petal", name = "ORCHID", price = 240, color = Color3.fromRGB(234, 128, 224)},
	{id = "mint", particleStyle = "leaf", name = "MINT", price = 360, color = Color3.fromRGB(142, 242, 180)},
	{id = "ember", particleStyle = "ember", name = "EMBER", price = 180, color = Color3.fromRGB(255, 126, 79)},
	{id = "cobalt", particleStyle = "comet", name = "COBALT", price = 300, color = Color3.fromRGB(111, 157, 255)},
	{id = "pearl", particleStyle = "snow", name = "PEARL", price = 450, color = Color3.fromRGB(240, 245, 255)},
	{id = "prism", particleStyle = "prism", name = "PRISM", price = 600, color = Color3.fromRGB(177, 145, 255)},
	{id = "crimson", particleStyle = "sparks", name = "CRIMSON", price = 750, color = Color3.fromRGB(255, 88, 131)},
	{id = "aurora", particleStyle = "mist", name = "AURORA", price = 900, color = Color3.fromRGB(85, 244, 225)},
}
Config.Titles = {
    {id = "rookie", name = "ROOKIE", price = 0, color = Color3.fromRGB(191, 204, 219), description = "Every race starts here."},
    {id = "climber", name = "CLIMBER", price = 80, color = Color3.fromRGB(137, 225, 184), description = "One clean landing at a time."},
    {id = "skybound", name = "SKYBOUND", price = 140, color = Color3.fromRGB(124, 208, 247), description = "Make your second jump count."},
    {id = "trailblazer", name = "TRAILBLAZER", price = 220, color = Color3.fromRGB(255, 190, 116), description = "Find your own route."},
    {id = "stormrider", name = "STORM RIDER", price = 320, color = Color3.fromRGB(176, 159, 249), description = "Keep your momentum."},
    {id = "architect", name = "ARCHITECT", price = 450, color = Color3.fromRGB(145, 235, 225), description = "Every jump has a plan."},
    {id = "crownseeker", name = "CROWN SEEKER", price = 650, color = Color3.fromRGB(247, 213, 129), description = "The finish is calling."},
    {id = "legend", name = "LEGEND", price = 900, color = Color3.fromRGB(245, 156, 203), description = "Let your runs speak."},
}
Config.Finishes = {
    {id = "none", name = "CLEAN FINISH", price = 0, color = Color3.fromRGB(191, 204, 219), particleStyle = "none", description = "A clean arrival at the finish."},
    {id = "halo", name = "HALO", price = 160, color = Color3.fromRGB(125, 220, 244), particleStyle = "ring", description = "A bright ring marks your finish."},
    {id = "confetti", name = "CONFETTI", price = 320, color = Color3.fromRGB(247, 194, 123), particleStyle = "confetti", description = "A burst of color at the finish."},
    {id = "starlight", name = "STARLIGHT", price = 520, color = Color3.fromRGB(192, 165, 255), particleStyle = "sparkle", description = "Leave a constellation behind."},
}
-- Rotates at 00:00 UTC. Only first-time sector rewards advance today's task.
Config.DailyQuests = {
    {id = "warmup", label = "Clear 6 sectors", target = 6, reward = 12},
    {id = "steady", label = "Clear 8 sectors", target = 8, reward = 18},
    {id = "explorer", label = "Clear 12 sectors", target = 12, reward = 24},
}
-- Reserved integration points. No real-money purchase is offered in this playtest build.
-- Enable only with durable receipt handling, real product IDs and live purchase tests.
Config.Monetization = {Enabled = false, VIPPassId = 0, DoubleCoinsPassId = 0, CoinPackProductId = 0, CoinPackAmount = 500}
return table.freeze(Config)
