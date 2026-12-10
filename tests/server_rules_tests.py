"""Actual shared/profile sources under deterministic in-memory service doubles."""
from pathlib import Path
import hashlib,json,subprocess,os,shutil
R=Path(__file__).resolve().parents[1]
Q=R/'.test-output'
Q.mkdir(exist_ok=True)
LUAU=os.environ.get('LUAU_BIN') or shutil.which('luau')
if not LUAU:raise SystemExit('Install Luau on PATH or set LUAU_BIN.')
text=r'''
local checks=0
local function check(value,name) assert(value,name);checks+=1;print('PASS '..name) end
local exports={}
local function require(_) return exports.SkillRules end
local timestamp,studio,writes,guid=1793534400,true,0,0
local storage={}
local store={UpdateAsync=function(_,key,callback) local result=callback(storage[key]);if result then storage[key]=result;writes+=1 end;return result end}
local chain={};function chain:WaitForChild(_) return self end
local services={DataStoreService={GetDataStore=function() return store end},RunService={IsStudio=function() return studio end},
 HttpService={GenerateGUID=function() guid+=1;return tostring(guid) end},ReplicatedStorage=chain}
local game={GameId=1,JobId='rush-test',GetService=function(_,name) return services[name] end}
local Color3={fromRGB=function(r,g,b) return {r,g,b} end}
local os={time=function() return timestamp end,clock=function() return 0 end}
local task={wait=function() end,spawn=function(fn) fn() end}
local warn=function() end
'''
sources={}
for rel,name in [('src/shared/SkillRules.luau','SkillRules'),('src/shared/Config.luau','Config'),('src/server/ProfileStore.luau','ProfileStore'),('src/server/RoundRules.luau','RoundRules'),('src/server/TowerRules.luau','TowerRules')]:
 source=(R/rel).read_text(encoding='utf-8');sources[rel]=hashlib.sha256((R/rel).read_bytes()).hexdigest()
 text+='\nlocal '+name+'=(function()\n'+source+'\nend)()\n'
 if name=='SkillRules':text+='exports.SkillRules=SkillRules\n'
text+=r'''
check(Config.Version=='0.11.4-rush' and Config.CourseVersion==11 and #Config.MapOrder==1 and Config.MapOrder[1]=='CrystalRun','New course version and single pilot')
check(Config.RoundDuration==90 and Config.Countdown==3,'Short real round timing')
local base=SkillRules.Stats({})
check(base.dashCooldown==Config.DashCooldown and base.dashSpeed==Config.DashSpeed and base.dashDuration==Config.DashDuration and base.doubleJumpSpeed==Config.DoubleJumpSpeed and base.doubleJumpCooldown==Config.DoubleJumpCooldown,'Map physics and skill base tuning agree')
local random={NextInteger=function(_,a,b) return a end}
for _,previous in {false,'CrystalRun'} do
 local choices=RoundRules.ChooseOptions(Config.MapOrder,previous or nil,random)
 check(#choices==1 and choices[1]=='CrystalRun','Single map options remain finite')
 check(RoundRules.Resolve(choices,{},random)=='CrystalRun','Single map resolves with no votes')
end
-- One finisher/forfeiter must not send the other racers back to the lobby.
local field={}
for i=1,10 do field[i]={finished=i<=8,forfeited=i==9} end
local function connected(_) return true end
local ended,reason,entrants,unfinished=RoundRules.RaceStatus(field,connected,35,50)
check(not ended and entrants==10 and unfinished==1,"Nine completed or forfeited leave the final runner racing")
field[10].finished=true
ended,reason=RoundRules.RaceStatus(field,connected,35,50)
check(ended and reason=="AllFinished","Round ends when the last connected runner finishes")
field[10].finished=false
ended,reason=RoundRules.RaceStatus(field,connected,0,90)
check(ended and reason=="TimeUp","Timer returns a field with an unfinished racer to results")
for d=0,3 do for j=0,3 do
 local stats=SkillRules.Stats({Dash=d,DoubleJump=j})
 check(math.abs(stats.dashCooldown-(3-.1*d))<.00001 and stats.doubleJumpSpeed==52+j and stats.doubleJumpCooldown==4,'Bounded stat pair '..d..'/'..j)
end end
check(SkillRules.Sanitize({Dash=0/0,DoubleJump=math.huge}).Dash==0,'Nonfinite upgrade data is discarded')
check(SkillRules.Sanitize({Dash=-2,DoubleJump=99}).DoubleJump==3,'Saved upgrade caps enforced')
check(SkillRules.Sanitize({Dash='3'}).Dash==0,'String level cannot forge an upgrade')
check(not SkillRules.CanDash(12.9,10,3) and SkillRules.CanDash(13,10,3),'Dash cooldown exact boundary')
check(not SkillRules.CanDoubleJump(false,true,0,10),'Ground request cannot add a jump')
check(not SkillRules.CanDoubleJump(true,false,0,10),'Third jump rejected')
check(not SkillRules.CanDoubleJump(false,false,nil,10),'Unknown air sequence rejected')
check(not SkillRules.CanDoubleJump(false,false,10,10.01),'Brief ground-loss does not arm jump')
check(SkillRules.CanDoubleJump(false,false,10,10.1),'One real airborne jump allowed')
check(SkillRules.CanDoubleJump(false,false,10,10.03193,35.694,2.294),'Fresh replicated rising sample allows legitimate second jump')
check(SkillRules.CanDoubleJump(false,false,10,10.01606,18.298,1.420),'Existing but 16ms-old airborne sample does not deny observed ascent')
check(SkillRules.CanDoubleJump(false,false,10,10.016,3,6.4),'Near-apex height proves a real jump despite a fresh sample')
check(not SkillRules.CanDoubleJump(true,false,10,10.016,35,6),'Observed ascent never grants a third jump')
check(not SkillRules.CanDoubleJump(false,true,10,10.016,35,6),'Observed ascent never bypasses current ground support')
check(not SkillRules.CanDoubleJump(false,false,10,10.016,math.huge,0/0),'Nonfinite observations cannot bypass minimum air sampling')
check(SkillRules.CanDoubleJump(false,false,10,10.1,35,2,-math.huge,4),'New round starts with double jump charged')
check(not SkillRules.CanDoubleJump(false,false,101,101.2,35,2,100,4),'Landing and fresh ascent do not bypass cooldown')
check(not SkillRules.CanDoubleJump(false,false,103,103.999,35,2,100,4),'Double jump is blocked just before four seconds')
check(SkillRules.CanDoubleJump(false,false,103,104,35,2,100,4),'Double jump becomes ready at exact four-second boundary')
check(not SkillRules.CanDoubleJump(true,false,103,105,35,2,100,4),'Cooldown expiry does not grant a third airborne jump')
check(not SkillRules.CanDoubleJump(false,true,nil,105,0,0,100,4),'Cooldown expiry does not grant a grounded extra jump')
local attemptedAt=100
for _,attempt in {100.01,100.5,101.2,103.9} do
 check(not SkillRules.CanDoubleJump(false,false,attempt-.1,attempt,35,2,attemptedAt,4),'Rejected repeat remains blocked at '..attempt)
end
check(SkillRules.CanDoubleJump(false,false,103.9,104,35,2,attemptedAt,4),'Rejected repeats do not postpone or refresh approval timestamp')
check(SkillRules.NextStage(0,5,5)==0 and SkillRules.NextStage(1,3,5)==1,'Cannot skip sections')
check(SkillRules.NextStage(2,2,5)==2 and SkillRules.NextStage(2,3,5)==3,'Only next milestone advances')
check(SkillRules.NextStage(2,0/0,5)==2 and SkillRules.NextStage(2,3.5,5)==2,'Malformed progress rejected')
local function crosses(x1,y1,z1,x2,y2,z2,approachSide)
 return TowerRules.CrossedFinishLine({X=x1,Y=y1,Z=z1},{X=x2,Y=y2,Z=z2},approachSide or 1,9,.1)
end
check(crosses(0,3,1,0,3,-1),'Walking through the stripe finishes')
check(crosses(-2,12,8,2,14,-8),'Air dash skipping the entire old volume finishes')
check(crosses(0,24,5,0,25,-4),'Double jump above the finish arch counts')
check(crosses(0,3,4,0,3,0),'Arriving exactly on the line counts')
check(crosses(9,4,2,9,5,-2),'Marked edge included')
check(not crosses(0,5,4,0,5,.01),'Before the line does not finish')
check(not crosses(0,4,-2,0,4,2),'Backward crossing does not finish')
check(not crosses(0,4,-2,0,4,-3),'Standing beyond the stripe is not a crossing')
check(not crosses(0,-2,5,0,-2,-5),'Passing under the course does not finish')
check(not crosses(10,5,4,10,6,-4),'Passing beside the stripe does not finish')
check(crosses(5,5,2,12,5,-2),'Diagonal dash uses its actual intersection')
check(not crosses(12,5,1,0,5,-6),'Ending inside the lane after missing the gate does not finish')
check(crosses(1,4,-2,1,4,2,-1),'Gate facing the other direction is supported')


local player={UserId=77};local p=ProfileStore.new(Config);local data,status=p:Load(player)
check(status=='session' and writes==0 and not p:Save(player,false),'Studio never writes live store')
check(data.skills.Dash==0 and data.skills.DoubleJump==0,'Old/new profiles receive free base skills')
check(not p:BuyUpgrade(player,'Dash') and data.skills.Dash==0,'Insufficient balance cannot unlock skill')
p:AddCoins(player,1000)
local frozen=SkillRules.Stats(data.skills);local frozenLevels=SkillRules.Sanitize(data.skills)
check(p:BuyUpgrade(player,'Dash') and data.coins==925 and data.skills.Dash==1,'Upgrade debits server price once')
check(frozen.dashCooldown==3 and frozenLevels.Dash==0,'Existing race copy cannot change after purchase')
check(math.abs(SkillRules.Stats(data.skills).dashCooldown-2.9)<.00001,'Next race sees purchased level')
check(p:BuyUpgrade(player,'Dash') and data.coins==775,'Second upgrade uses its own price')
check(p:BuyUpgrade(player,'Dash') and data.coins==525,'Third upgrade uses capped final price')
check(not p:BuyUpgrade(player,'Dash') and data.coins==525,'Repeated max purchase cannot debit')
check(not p:BuyUpgrade(player,'Updraft') and not p:BuyUpgrade(player,{}),'Unknown/malformed upgrade rejected')
check(p:BuyUpgrade(player,'DoubleJump') and data.coins==450 and data.skills.DoubleJump==1,'Second skill independent')
check(frozen.doubleJumpSpeed==52 and frozen.doubleJumpCooldown==4 and SkillRules.Stats(data.skills).doubleJumpSpeed==53 and SkillRules.Stats(data.skills).doubleJumpCooldown==4,'Height purchase preserves frozen race stats and fixed cooldown')
local old=p:_sanitize({courseVersion=8,coins=888,xp=1200,owned={ice=true,solar=true},equipped='solar',
 titleOwned={rookie=true,climber=true},titleEquipped='climber',finishOwned={none=true,halo=true},finishEquipped='halo',
 best={Skyline=75,Clockwork=80,Freight=85,Afterimage=90,Scaffold=95,Switchback=100}})
check(old.coins==888 and old.xp==1200 and old.equipped=='solar' and old.titleEquipped=='climber' and old.finishEquipped=='halo','Migration preserves earned balances and cosmetic ownership')
for _,id in {'Skyline','Clockwork','Freight','Afterimage','Scaffold','Switchback'} do check(old.legacyBest[id]~=nil,'Archive retired '..id..' time') end
check(old.best.CrystalRun==nil and old.skills.Dash==0 and old.skills.DoubleJump==0,'No old course time or skill power leaks into new route')
check(p:SetBest(player,'CrystalRun',40,{Dash=0,DoubleJump=0}),'Record base-skill personal best')
check(p:SetBest(player,'CrystalRun',32,{Dash=3,DoubleJump=1}),'Record upgraded personal best separately')
check(p:GetBest(player,'CrystalRun',{Dash=0,DoubleJump=0})==40 and p:GetBest(player,'CrystalRun',{Dash=3,DoubleJump=1})==32,'Loadout record separation')
check(not p:SetBest(player,'CrystalRun',35,{Dash=3,DoubleJump=1}),'Slower result does not replace best')
local saved=p:_sanitize(data)
check(saved.skillBest.CrystalRun.D0J0==40 and saved.skillBest.CrystalRun.D3J1==32,'Loadout records survive sanitization')
local corrupt=p:_sanitize({courseVersion=11,skillBest={CrystalRun={D9J9=1,D0J0=0/0,D3J3=30}}})
check(corrupt.skillBest.CrystalRun.D9J9==nil and corrupt.skillBest.CrystalRun.D0J0==nil and corrupt.skillBest.CrystalRun.D3J3==30,'Arbitrary record keys and nonfinite times discarded')
local priorRush=p:_sanitize({courseVersion=9,coins=812,xp=1200,skills={Dash=2,DoubleJump=3},owned={ice=true,solar=true},equipped='solar',
 best={CrystalRun=48},skillBest={CrystalRun={D0J0=48,D2J3=39,D9J9=1,D1J1=0/0},FakeMap={D0J0=1}}})
check(priorRush.courseVersion==11 and priorRush.coins==812 and priorRush.skills.Dash==2 and priorRush.skills.DoubleJump==3 and priorRush.equipped=='solar','Course 9 migration preserves coins, upgrades and cosmetics')
check(priorRush.best.CrystalRun==nil and priorRush.skillBest.CrystalRun==nil,'Course 9 times never compete on revised geometry')
check(priorRush.legacyBest.CrystalRun==48 and priorRush.legacySkillBest['9'].CrystalRun.D0J0==48 and priorRush.legacySkillBest['9'].CrystalRun.D2J3==39,'Course 9 base and upgraded times are archived separately')
check(priorRush.legacySkillBest['9'].CrystalRun.D9J9==nil and priorRush.legacySkillBest['9'].CrystalRun.D1J1==nil and priorRush.legacySkillBest['9'].FakeMap==nil,'Retired loadout archive remains bounded and finite')
local priorAgain=p:_sanitize(priorRush)
check(priorAgain.legacySkillBest['9'].CrystalRun.D2J3==39 and priorAgain.skills.DoubleJump==3,'Retired loadout history survives another save/load sanitization')
local priorTen=p:_sanitize({courseVersion=10,coins=812,skills={Dash=2,DoubleJump=3},owned={ice=true,solar=true},equipped='solar',
 best={CrystalRun=56},legacyBest={CrystalRun=48},skillBest={CrystalRun={D0J0=56,D2J3=43}},legacySkillBest=priorRush.legacySkillBest})
check(priorTen.courseVersion==11 and priorTen.coins==812 and priorTen.skills.Dash==2 and priorTen.skills.DoubleJump==3 and priorTen.equipped=='solar','Course 10 migration keeps balance, upgrades and cosmetics')
check(priorTen.best.CrystalRun==nil and priorTen.skillBest.CrystalRun==nil and priorTen.legacyBest.CrystalRun==56,'New geometry resets records and keeps newest retired base time')
check(priorTen.legacySkillBest['9'].CrystalRun.D2J3==39 and priorTen.legacySkillBest['10'].CrystalRun.D2J3==43,'Course 9 and 10 loadout records coexist independently')
local laterConfig=table.clone(Config);laterConfig.MapOrder={'FutureMap'}
local laterStore=ProfileStore.new(laterConfig);local afterRemoval=laterStore:_sanitize(priorTen)
check(afterRemoval.legacySkillBest['9'].CrystalRun.D0J0==48 and afterRemoval.legacySkillBest['10'].CrystalRun.D0J0==56 and afterRemoval.legacyBest.CrystalRun==56,'Removing historical map from active pool does not erase archives')
local poisoned=p:_sanitize({courseVersion=11,legacySkillBest={['9']={CrystalRun={D0J0=48},Bogus={D0J0=1}},['10']={CrystalRun={D2J3=43,D9J9=1,D1J1=math.huge}},['999']={CrystalRun={D0J0=1}}}})
check(poisoned.legacySkillBest['999']==nil and poisoned.legacySkillBest['9'].Bogus==nil and poisoned.legacySkillBest['10'].CrystalRun.D9J9==nil and poisoned.legacySkillBest['10'].CrystalRun.D1J1==nil,'Multi-course archive keeps strict course/map/loadout and finite allowlists')
p:BeginStageRound(1);local before=data.coins
check(not p:RecordStage(player,1,5,5),'Reward ledger rejects skipped sector')
for stage=1,5 do check(p:RecordStage(player,1,stage,5),'Sequential reward '..stage) end
check(data.coins==before+5*Config.StageReward,'Exactly one full set of sector rewards')
local after=data.coins
check(not p:RecordStage(player,1,1,5) and not p:RecordStage(player,1,5,5) and data.coins==after,'Restart and finish cannot farm earlier rewards')
studio=false
storage.player_88={version=3,courseVersion=8,coins=888,xp=1200,owned={ice=true,solar=true},equipped='solar',best={Skyline=75}}
local returning={UserId=88};local migrating=ProfileStore.new(Config);local migrated,migratedStatus=migrating:Load(returning)
check(migratedStatus=='saved' and migrated.version==4 and migrated.coins==888 and migrated.equipped=='solar' and migrated.legacyBest.Skyline==75,'Previous schema 3 loads and migrates through live storage gate')
check(migrating:Save(returning,true) and storage.player_88.version==4 and storage.player_88.coins==888,'Migrated profile saves new schema with balance intact')
storage.player_90={version=4,courseVersion=9,coins=812,skills={Dash=2,DoubleJump=3},best={CrystalRun=48},skillBest={CrystalRun={D0J0=48,D2J3=39}}}
local priorPlayer={UserId=90};local priorStore=ProfileStore.new(Config);local priorData,priorStatus=priorStore:Load(priorPlayer)
check(priorStatus=='saved' and priorData.courseVersion==11 and priorStore:Save(priorPlayer,true) and storage.player_90.legacySkillBest['9'].CrystalRun.D2J3==39 and storage.player_90.skills.DoubleJump==3,'Course 9 archive and upgrades survive real Load to Save migration path')
storage.player_91={version=4,courseVersion=10,coins=812,skills={Dash=2,DoubleJump=3},best={CrystalRun=56},legacyBest={CrystalRun=48},skillBest={CrystalRun={D0J0=56,D2J3=43}},legacySkillBest=priorRush.legacySkillBest}
local tenPlayer={UserId=91};local tenStore=ProfileStore.new(Config);local tenData,tenStatus=tenStore:Load(tenPlayer)
check(tenStatus=='saved' and tenData.courseVersion==11 and tenStore:Save(tenPlayer,true) and storage.player_91.legacySkillBest['10'].CrystalRun.D2J3==43 and storage.player_91.legacySkillBest['9'].CrystalRun.D2J3==39 and storage.player_91.coins==812,'Course 10 Load to Save migration preserves both histories and balance')
storage.player_89={version=99,coins=12345,unknownFutureField=true}
local futureStore=ProfileStore.new(Config);local _,futureStatus=futureStore:Load({UserId=89})
check(futureStatus=='error' and storage.player_89.version==99 and storage.player_89.coins==12345 and storage.player_89.unknownFutureField,'Unknown future schema remains untouched')
local live={UserId=99};local liveStore=ProfileStore.new(Config);local liveData,liveStatus=liveStore:Load(live)
liveStore:AddCoins(live,400);check(liveStore:BuyUpgrade(live,'DoubleJump'),'Persistent-mode double jump transaction')
check(liveStore:Save(live,false),'Mock durable save completes')
check(storage.player_99.skills.DoubleJump==1 and storage.player_99.coins==325,'Upgrade and debit saved atomically in same profile')
check(liveStore:Save(live,true),'Release session lock')
local loadedStore=ProfileStore.new(Config);local loaded=loadedStore:Load(live)
check(loaded.skills.DoubleJump==1 and loaded.coins==325,'Rejoin loads upgraded skill and exact balance')
print('CHECKS '..checks)
'''
(Q/'server_rules_tests.luau').write_text(text,encoding='utf-8')
result=subprocess.run([str(LUAU),str(Q/'server_rules_tests.luau')],capture_output=True,text=True)
checks=sum(line.startswith('PASS ') for line in result.stdout.splitlines())
report={'passed':result.returncode==0,'checks':checks,'sources':sources,'scope':'Actual rules/profile code with deterministic service doubles. Does not prove live DataStore, network physics or player input.','output':result.stdout,'errors':result.stderr}
(Q/'server-rules-results.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'passed':report['passed'],'checks':checks,'errors':result.stderr}));assert result.returncode==0,result.stderr
