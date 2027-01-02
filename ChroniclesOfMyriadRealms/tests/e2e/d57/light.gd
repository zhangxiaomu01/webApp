extends "res://tests/e2e/d57/scene.gd"

const PLACES=[[59,49],[63,49],[54,46],[54,44],[62,52]]
const CHANNELS=["nightFactor","lampFactor","shadeFactor"]

func channels()->Vector3:
    return Vector3(game.get(CHANNELS[0]),game.get(CHANNELS[1]),game.get(CHANNELS[2]))

func click(x:int,y:int):
    for down in [true,false]:
        var e:=InputEventMouseButton.new()
        e.button_index=MOUSE_BUTTON_LEFT
        e.pressed=down
        e.position=Vector2(x,y)
        e.global_position=e.position
        root.push_input(e,true)
    await frames(2)

func ui():
    await click(1220,30)
    expect(game.get("closet"),"open panel via mouse")
    key(KEY_F2)
    await frames(3)
    await click(1015,31)
    await click(1290,220)
    expect(game.get("hideUi") and not game.get("male") and game.get("lighting")==0,"hidden UI received click")
    key(KEY_F2)
    await frames(3)
    await click(1290,220)
    expect(not game.get("hideUi") and game.get("male"),"restored buttons inactive")
    await click(1100,220)
    key(KEY_ESCAPE)
    await frames(2)
    expect(not game.get("closet") and not game.get("male"),"Esc returns to play")
    await click(1015,31)
    expect(game.get("lighting")==1 and game.get("paused"),"manual light via top bar")
    key(KEY_T)
    key(KEY_T)
    print("UI hide, blocked hidden clicks, restored wardrobe, Escape and light controls checked")

func locations()->Array:
    var samples:=[]
    for n in 5:
        key(KEY_5+n)
        await frames(10)
        var actual:Vector2=game.get("visual")
        var expected:=Vector2(PLACES[n][0]*36+18,PLACES[n][1]*36+18)
        expect(actual.distance_to(expected)<.1,"location "+str(n+5))
        samples.append(channels())
    print("lighting mode ",game.get("lighting")," at spots 5 to 9 ",samples)
    key(KEY_HOME)
    await frames(5)
    expect(game.get("visual")==Vector2(59*36+18,49*36+18),"home location")
    return samples

func routes():
    # Continuous key input at 10 Hz. Traverse the door and the lantern pool
    # without jumping between preview marks during either motion.
    key(KEY_T)
    key(KEY_T)
    key(KEY_8)
    await frames(3)
    var inside:Vector2=game.get("visual")
    var shade:=[]
    send(KEY_S,true)
    for i in 62:
        await frames(1)
        shade.append(channels().z)
    send(KEY_S,false)
    var outside:Vector2=game.get("visual")
    print("Through clinic ",inside," to ",outside," shade range ",shade.min(),"..",shade.max())
    expect(outside.y-inside.y>125 and shade.max()>.5 and shade.min()<.05,"through door at x=54")
    key(KEY_5)
    await frames(3)
    send(KEY_D,true)
    var intensity:=[]
    for i in 74:
        await frames(1)
        intensity.append(channels().y)
    send(KEY_D,false)
    var peak:int=intensity.find(intensity.max())
    print("Passing lamp ",intensity.front()," -> ",intensity.max()," at tick ",peak," -> ",intensity.back())
    expect(peak>0 and peak<73 and intensity.max()>.5 and intensity.front()<.1 and intensity.back()<.1,"local light approach and departure")

func run():
    var f:=FileAccess.open(SAVE,FileAccess.WRITE)
    f.store_string(MARKER)
    f.close()
    game=load("res://Main.tscn").instantiate()
    root.add_child(game)
    await frames(32)
    expect(game.get("paused") and game.get("lighting")==0,"initial natural daylight")
    await ui()
    var start:float=game.get("clock")
    var day:=await locations()
    key(KEY_T)
    await frames(10)
    await locations()
    key(KEY_T)
    await frames(10)
    var night:=await locations()
    expect(night[0].x>day[0].x,"night override")
    expect(day[1].y<.001 and night[1].y>night[0].y+.1,"bridge light response")
    expect(day[2].z>day[0].z+.01 and day[3].z>day[0].z+.01,"roof shading")
    key(KEY_T)
    await frames(10)
    expect(game.get("clock")==start and game.get("lighting")==0,"preview changes clock")
    key(KEY_6)
    await frames(10)
    var first:=channels()
    var previous:=first
    print("10 Hz route at bridge light, columns night / lamp / shade, times inferred from 09:35 + 2 minutes per second")
    var checkpoint:=0
    var largest:=Vector3.ZERO
    var daytime:=[]
    var nighttime:=[]
    var dawn:=[]
    var dusk:=[]
    key(KEY_P)
    var tick:=0
    while tick<8000:
        tick+=1
        await frames(1)
        var elapsed:float=game.get("clock")-start
        var absolute:=575+floori(elapsed*2+.00001)
        var now:=absolute%1440
        var actual:=channels()
        if not actual.is_finite() or actual[actual.min_axis_index()]<-.001 or actual[actual.max_axis_index()]>1.001:
            expect(false,"light factor out of range at "+str(now))
            break
        largest=largest.max((actual-previous).abs())
        previous=actual
        if now>=440 and now<=995:daytime.append(actual.x)
        if now>=1210 or now<=230:nighttime.append(actual.x)
        if now>=240 and now<=420:dawn.append(actual.x)
        if now>=1005 and now<=1200:dusk.append(actual.x)
        if absolute>=checkpoint:
            print("%02d:%02d"%[int(now/60),now%60]," ",actual)
            checkpoint=(int(absolute/30)+1)*30
        if absolute==1440 and game.get("lighting")==0:
            key(KEY_P)
            await frames(50)
            expect(channels().is_equal_approx(actual) and is_equal_approx(game.get("clock")-start,elapsed),"paused midnight drift")
            key(KEY_T)
            await frames(5)
            print("midnight manual sunset ",channels())
            key(KEY_T)
            key(KEY_T)
            await frames(12)
            expect(game.get("lighting")==0 and channels().is_equal_approx(actual),"return to natural midnight")
            key(KEY_P)
            # Run the override once even though a world minute spans five ticks.
            while absolute==1440:
                await frames(1)
                absolute=575+floori((game.get("clock")-start)*2+.00001)
        if elapsed>=720-.00001:break
    print("Day/night ranges ",daytime.min(),"..",daytime.max()," / ",nighttime.min(),"..",nighttime.max()," peak adjacent step ",largest)
    expect(not daytime.is_empty() and not nighttime.is_empty() and daytime.max()<nighttime.min(),"night response missing")
    expect(daytime.max()<.01 and nighttime.min()>.99 and largest.x<.02,"abrupt or incomplete transition")
    expect(dawn.size()>800 and dusk.size()>800,"missing dawn or dusk")
    var reversed_steps:=0
    for i in range(1,dawn.size()):
        if dawn[i]>dawn[i-1]+.000001:reversed_steps+=1
    for i in range(1,dusk.size()):
        if dusk[i]<dusk[i-1]-.000001:reversed_steps+=1
    print("Dawn frames ",dawn.size()," dusk frames ",dusk.size()," reversed steps ",reversed_steps)
    expect(reversed_steps==0,"non-monotonic dawn or dusk")
    expect(tick<8000 and channels().distance_to(first)<.03,"day cycle incomplete")
    await routes()
    expect(FileAccess.get_file_as_string(SAVE)==MARKER and not FileAccess.file_exists("user://d57-look.json") and not FileAccess.file_exists("user://d57-look-v2.json"),"unexpected save")
    if errors==0:print("PASS D57 light complete")
    quit(1 if errors else 0)
