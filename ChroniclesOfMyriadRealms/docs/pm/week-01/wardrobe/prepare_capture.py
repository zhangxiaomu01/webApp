"""Isolated R9 audit build. Do not patch the user's running game or save data."""
import json, shutil, sys
from pathlib import Path

root=Path(__file__).resolve().parents[4]
wrist='--wrist' in sys.argv
roster='--roster' in sys.argv
assert not (roster and wrist)
dst=root/'.godot/testing/d59pm'/('roster' if roster else 'wrist' if wrist else 'capture')
data=json.loads((dst/'assets/HumanRealtime/appearance.json').read_text())
assert (dst/'assets/HumanRealtime/Human.glb').exists()
for name in ['Main.tscn','Daqianlu.csproj','project.godot']:
    shutil.copyfile(root/name,dst/name)
for name in ['assets/region','assets/demo']:
    (dst/name).mkdir(exist_ok=True,parents=True)
    for f in (root/name).iterdir():
        if f.suffix in ('.json','.png'):shutil.copyfile(f,dst/name/f.name)
for name in ['src','tests/unit']:
    (dst/name).mkdir(exist_ok=True,parents=True)
    for f in (root/name).glob('*.cs'):
        shutil.copyfile(f,dst/name/f.name)
def patch(name,a,b):
    f=dst/name
    s=f.read_text(encoding='utf8')
    assert s.count(a)==1,(name,a)
    f.write_text(s.replace(a,b),encoding='utf8')
patch('project.godot','custom_user_dir_name="DaqianluDemo"','custom_user_dir_name="DaqianluReviewD59"')
robes=data['robes']
assert robes[:3]==['RobeWhite','RobeJade','RobePlum']
labels={'RobeWind':'逐风','RobeNight':'藏夜','RobePine':'松岭','RobeHerb':'青囊','RobeRain':'听雨','RobeGuard':'镇关','RobeFerry':'渡川'}
indices=[1,2,3]+[4+list(labels).index(r) for r in robes[3:]]
anchor='new("robe.plum","墨梅","RobePlum","chest",.75f,1.08f)'
patch('src/HumanLook.cs',anchor,anchor+''.join(',new("review.'+r+'","'+labels[r]+'","'+r+'","chest")' for r in robes[3:]))
if 'MaleBinding' in data['meshes']:
    patch('src/HumanRig.cs','public void Dress(HumanLook look)\n    {','''public void Dress(HumanLook look)
    {
        parts["MaleBinding"].Visible = look.Face == "face.m" && !look.Robe.StartsWith("review.");''')
    patch('src/HumanRig.cs','name.StartsWith("Face") ? 3','(name.StartsWith("Face") || name == "MaleBinding") ? 3')
patch('src/HumanRig.cs','    public void Dress(HumanLook look)','''    public void AuditProfile(int index,float height)
    {
        string mark=$"Sample{index:D2}N";
        foreach(var (name,node) in parts) node.Visible=name.Contains(mark);
        actor.Scale=Vector3.One*(height*.01f);
    }
    public void AuditStyle(int hair, int face)
    {
        foreach(var (name, node) in parts)
        {
            if(name.Contains("Sample")) node.Visible=false;
            if(name.StartsWith("HairReview")) node.Visible = name == $"HairReview{hair:D2}";
            if(name.StartsWith("FaceReview")) node.Visible = name == $"FaceReview{face:D2}";
        }
        if(hair!=0) {
            parts["HairLong"].Visible=hair==1;
            parts["HairPony"].Visible=hair==7;
        }
        if(face!=0) parts["FaceM"].Visible=parts["FaceF"].Visible=false;
    }
    public void Dress(HumanLook look)''')
# Retain original pose sampling and lighting. Only change shot choices and output rectangles.
f=dst/'src/RealtimeCapture.cs'
s=f.read_text(encoding='utf8')
s=s[:s.index('    void SetRigFrame(int index)')]
s+='''
    static readonly int[] Catalog = [NUMBERS];
    readonly bool reviewMotion = System.Array.IndexOf(OS.GetCmdlineUserArgs(),"--wardrobe-reel") >= 0;
    readonly bool reviewTurn = System.Array.IndexOf(OS.GetCmdlineUserArgs(),"--wardrobe-turn") >= 0;
    const int Chapter = 168;
    const int Trial = 240;
    static readonly int[] PathDirs = [0,4,1,5,2,6,3,7];
    Vector2 trialStart;
    void TrialStep(int frame)
    {
        int pr=frame/Trial, tick=frame%Trial, step=tick-12;
        if(tick==0){
            MotionHome();trialStart=visual;
            zoom=aim=CloseView;rig.FrameForZoom(zoom);
            lighting=0;running=closet=false;hideUi=true;travelError=Vector2.Zero;
            queuedStroke=-1;
            Wear(HumanLook.Default);rig.AuditProfile(pr+1,Heights[pr]);
            rig.ResetSwing();rig.Pose(0,0,0,false,false,0);
        }
        if(step>=0 && step<=208 && step%26==0){
            void Toggle(int dir,bool down){
                var unit=BailuSteps[dir];
                if(unit.X!=0)KeyEvent(unit.X>0?Key.D:Key.A,down);
                if(unit.Y!=0)KeyEvent(unit.Y>0?Key.S:Key.W,down);
            }
            if(step>0)Toggle(PathDirs[step/26-1],false);
            if(step==104 || step==208)KeyEvent(Key.Shift,step==104);
            if(step<208)Toggle(PathDirs[step/26],true);
        }
        AdvanceRealtime(1.0/30.0);
        camera=camera.Lerp(visual,1-MathF.Exp(-10f/30));
        if(step>=0 && step<208 && (motionClip!=1 || motionDir!=PathDirs[step/26] || running!=(step>=104))){
            GD.PrintErr($"Trial {pr+1} halted at {tick} {visual} dir={motionDir}, clip={motionClip}");
            GetTree().Quit(1);
        }
        if(tick==Trial-1){
            GD.Print($"Turn P{pr+1:D2} frames=240 moved=208 offset={visual.DistanceTo(trialStart)}");
            if(motionClip!=0 || visual.DistanceTo(trialStart)>.01) GetTree().Quit(1);
        }
    }
    void ReviewStep(int frame)
    {
        int actor = frame/Chapter, t=frame%Chapter;
        int wi=actor%Catalog.Length, sex=actor/Catalog.Length;
        Key side = sex==0 ? Key.D : Key.A;
        if(t==0){
            MotionHome();
            zoom=aim=CloseView;rig.FrameForZoom(zoom);
            motionChoice=(wi+2*sex)%4;
            lighting=0; running=closet=false; hideUi=true;
            travelError=Vector2.Zero;queuedStroke=-1;
            int charm = wi switch {0 => 1, 1 => 1-sex, 2 => sex==0 ? 1 : 2, _ => 0};
            Wear(HumanLook.FromSlots(sex,sex,wi,charm));
            rig.AuditStyle(0,0);
            rig.ResetSwing();rig.Pose(0,0,0,false,false,0);
        }
        if(t==17)KeyEvent(side);
        if(t==41)KeyEvent(Key.Shift);
        if(t==68){ KeyEvent(side,false);KeyEvent(Key.Shift,false); }
        if(t==76)KeyEvent(Key.Space);
        if(t==86 && motionClip!=HumanRig.Draw){GetTree().Quit(1);throw new Exception("Review draw failed");}
        if(t==149)KeyEvent(Key.S);
        if(t==154)KeyEvent(Key.S,false);
        AdvanceRealtime(1.0/30.0);
        camera=camera.Lerp(visual,1-MathF.Exp(-10f/30));
        if(t==Chapter-1){
            if(motionClip!=0){GetTree().Quit(1);throw new Exception("Review idle failed");}
            GD.Print($"Review W{Catalog[wi]} sex={sex} strike={motionChoice+1} at {visual}");
        }
    }
    static readonly string[] Looks = ["front","back","turn","street","run","sweep","thrust","night"];
    static int SampleCount => EXTRA;
    static readonly float[] Heights = [HEIGHTS];
    // First three profile views are the existing contact sheets. Then inspect
    // three poses over all eight headings. Trial models have no sword equipped.
    const int ViewsPerProfile = 3 + 3 * 8;
    static int TotalWear => Catalog.Length*2*Looks.Length;
    const int sizeX = 206, sizeY = 212;
    void SetRigFrame(int index)
    {
        if(reviewTurn){
            Directory.CreateDirectory(Path.Combine(rigDir,"turn"));
            TrialStep(index);
            return;
        }
        if(reviewMotion){
            Directory.CreateDirectory(Path.Combine(rigDir,"reel"));
            ReviewStep(index);
            return;
        }
        int n = Catalog.Length;
        int sample = index-TotalWear;
        if(sample>=60){
            int pr=(sample-60)%Heights.Length;
            int view=(sample-60)/Heights.Length;
            Wear(HumanLook.Default);
            rig.AuditProfile(pr+1,Heights[pr]);
            hideUi=true;closet=false;zoom=aim=view==2?DefaultZoom:CloseView;rig.FrameForZoom(zoom);
            int pose=view<3 ? 0 : (view-3)/8;
            lighting=0;running=pose==2;motionDir=view>=3 ? (view-3)%8 : view==1?4:0;
            motionClip=pose==0 ? 0 : 1;motionChoice=0;
            rig.Pose(motionDir,motionClip,0,running,false,pose==1?10.0/60:pose==2?.13:0);return;
        }
        if(sample>=0){
            int hair = sample<48 ? 1+sample%24 : sample<54 ? 1 : 7;
            int face = sample>=48 ? sample-47 : 0;
            Wear(HumanLook.FromSlots(face>6?1:0,hair==7?1:0,0,1));
            rig.AuditStyle(hair,face);
            hideUi=true;closet=false;zoom=aim=CloseView;rig.FrameForZoom(zoom);
            lighting=0;running=false;motionDir=sample>=24 && sample<48 ? 4 : 0;
            motionClip=0;motionChoice=0;
            rig.Pose(motionDir,0,0,false,false,0);return;
        }
        int row = index/n;
        int sex = row % 2;
        string kind=Looks[row/2];
        int wi = index % n;
        int charm = wi switch {0 => 1, 1 => 1-sex, 2 => sex==0 ? 1 : 2, _ => 0};
        Wear(HumanLook.FromSlots(sex,sex,wi,charm));
        rig.AuditStyle(0,0);
        hideUi=true; closet=false;
        zoom=aim=kind=="street" ? DefaultZoom : CloseView;
        rig.FrameForZoom(zoom);
        lighting=kind=="night" ? 2 : 0;
        running=kind=="run";
        motionDir=kind switch {"back"=>4,"turn"=>1,"run" or "sweep" or "thrust"=>6,_=>0};
        motionClip=kind switch {"run"=>1,"sweep"=>5,"thrust"=>4,_=>0};
        motionChoice=Math.Max(0,motionClip-2);
        double t=kind switch {"run"=>.13,"sweep"=>.617,"thrust"=>.45,_=>0};
        rig.Pose(motionDir,motionClip,0,running,false,t);
    }
    void CaptureRealtime()
    {
        int t=++frameCount-8;
        if(reviewMotion || reviewTurn){
            if(t<0)return;
            using var texture=GetViewport().GetTexture().GetImage();
            using var shot=texture.GetRegion(new Rect2I(384,122,672,480));
            if(shot.SavePng(Path.Combine(rigDir,reviewTurn?"turn":"reel",$"{t:D4}.png"))!=Error.Ok)throw new IOException("Reel");
            if(reviewTurn){
                if(t+1==Trial*Heights.Length){GD.Print($"Turn complete {t+1}");GetTree().Quit();return;}
                TrialStep(t+1);return;
            }
            if(t+1==Chapter*2*Catalog.Length){GD.Print($"Reel complete {t+1}"); GetTree().Quit();return;}
            ReviewStep(t+1);return;
        }
        if(t<0 || t%6!=0) return;
        int i=t/6, n=Catalog.Length;
        int row=i/n;
        string kind=i>=TotalWear?"sample":Looks[row/2];
        using var screen=GetViewport().GetTexture().GetImage();
        if(screen.GetWidth()!=1440 || screen.GetHeight()!=840)
            throw new Exception($"Review viewport must be 1440x840, got {screen.GetSize()}");
        string id=$"W{Catalog[i%n]:D2}-{(row%2==0?"f":"m")}-{kind}";
        int sample=i-TotalWear;
        if(sample>=0)id=sample<48 ? $"H{1+sample%24:D2}-"+(sample<24?"front":"back") : $"Face{sample-47:D2}";
        int profileView=sample<60 ? -1 : (sample-60)/Heights.Length;
        if(profileView>=0){
            string suffix=profileView<3 ? (new[]{"front","back","street"})[profileView] :
                $"v{(profileView-3)/8}d{(profileView-3)%8}";
            id=$"P{1+(sample-60)%Heights.Length:D2}-{suffix}";
        }
        bool wide=kind is "sweep" or "thrust" or "run";
        var rect=wide ? new Rect2I(576,253,390,262) : profileView>=3 ?
            new Rect2I(596,261,248,248) : new Rect2I(617,282,sizeX,sizeY);
        using var frame=screen.GetRegion(rect);
        if(frame.SavePng(Path.Combine(rigDir,id+".png"))!=Error.Ok) throw new IOException(id);
        if(kind=="front"){
            if(angleSheet==null){
                angleSheet=Image.CreateEmpty(624,427,false,screen.GetFormat());
                angleSheet.Fill(new Color("1a2a27"));
            }
            if(i%n<3)angleSheet.BlitRect(screen,rect,new Vector2I(i%n*209,row*215));
            if(i==2*n-1){
                angleSheet.SavePng(Path.Combine(rigDir,"matched.png"));angleSheet.Dispose();angleSheet=null;
            }
        }
        if(i+1==TotalWear+SampleCount+ViewsPerProfile*Heights.Length){ GD.Print($"Review complete {i+1}");GetTree().Quit();return;}
        SetRigFrame(i+1);
    }
}
'''.replace('NUMBERS',','.join(str(i) for i in indices)).replace('EXTRA','60' if data.get('looks') else '0')
if roster:
    assert len(data['profiles'])==24
    s=s.replace('ViewsPerProfile = 3 + 3 * 8','ViewsPerProfile = 3')
if wrist:
    assert len(data['profiles'])==3
    s=s[:s.index('    void SetRigFrame(int index)')]+'''
    void SetRigFrame(int index)
    {
        int pr=index%3, direction=index/3%8, frame=index/24%5+22;
        Wear(HumanLook.Default);
        rig.AuditProfile(pr+1,Heights[pr]);
        hideUi=true;closet=false;zoom=aim=index>=120?DefaultZoom:CloseView;rig.FrameForZoom(zoom);
        lighting=0;running=false;motionDir=direction;motionClip=HumanRig.Return;
        rig.Pose(motionDir,motionClip,0,false,false,frame/60.0);
    }
    void CaptureRealtime(){
        int t=++frameCount-8;
        if(t<0||t%6!=0)return;
        int i=t/6;
        using var screen=GetViewport().GetTexture().GetImage();
        using var view=screen.GetRegion(i>=120?new Rect2I(664,350,112,112):new Rect2I(600,272,240,240));
        string id=$"Wrist-{i/120}-{i%3}-{i/3%8}-{i/24%5+22}";
        if(view.SavePng(Path.Combine(rigDir,id+".png"))!=Error.Ok)throw new IOException(id);
        if(i==239){GD.Print("Review complete 240");GetTree().Quit();return;}
        SetRigFrame(i+1);
    }
}
'''
f.write_text(s.replace('HEIGHTS',','.join(str(x['height'])+'f' for x in data.get('profiles',[]))),encoding='utf8')
print(dst,indices)
