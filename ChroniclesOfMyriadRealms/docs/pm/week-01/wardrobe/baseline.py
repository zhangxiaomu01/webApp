"""Compare the original R9 runtime and the exported D59 projection at D60's camera.
Prepares a separate audit folder under .godot for each model. No user project edits.
"""
import json,sys,hashlib,shutil
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[3]
tmp=root/'.godot/testing/d59pm'
assert sys.argv[1] in ['base','new']
control='--control' in sys.argv
old=sys.argv[1]=='base' or control
stage=tmp/(('control-' if control else 'pose-')+sys.argv[1])
art=stage/'assets/HumanRealtime'
art.mkdir(parents=True,exist_ok=True)
meta=json.loads((here/'plates/appearance.json').read_text(encoding='utf-8'))
if old:
    model=root/'assets/HumanRealtime/Human.glb'
    meta['robes']=meta['robes'][:3]
    meta['meshes']=[]
    meta['profiles']=[]
else:
    model=tmp/'capture/assets/HumanRealtime/Human.glb'
    assert hashlib.sha256(model.read_bytes()).hexdigest()==meta['glb']
meta['glb']=hashlib.sha256(model.read_bytes()).hexdigest()
shutil.copyfile(model,art/'Human.glb')
(art/'appearance.json').write_text(json.dumps(meta),encoding='utf8')
# Reuse the isolated capture job with the selected folder. R9 has no separate MaleBinding.
script=(here/'prepare_capture.py').read_text(encoding='utf8')
a=script.index("dst=root/")
b=script.index("data=json",a)
script=script[:a]+'dst=stage\n'+script[b:]
exec(compile(script,str(here/'prepare_capture.py'),'exec'))
cs=stage/'src/RealtimeCapture.cs'
source=cs.read_text(encoding='utf8').split('    static readonly int[] Catalog')[0]
source+="""
    static readonly int[] KeyCounts=[53,53,73,70,61,77,37,22,31];
    const int Poses=477;
    bool street=System.Array.IndexOf(OS.GetCmdlineUserArgs(),"--pose-street")>=0;
    string batch => street ? "street":"close";
    System.IO.StreamWriter hashes;
    // Simultaneously start the two isolated projects under the same Windows user.
    // Compare the same frame directly. Separate launches may round colors differently.
    readonly bool reference=BASE;
    System.IO.Pipes.PipeStream channel;
    byte[] peer;
    StreamWriter delta;
    void Connect(){
        string id="BailuD59Twin-"+batch;
        if(reference){
            var server=new System.IO.Pipes.NamedPipeServerStream(id,System.IO.Pipes.PipeDirection.Out,1,
                System.IO.Pipes.PipeTransmissionMode.Byte,System.IO.Pipes.PipeOptions.CurrentUserOnly|System.IO.Pipes.PipeOptions.Asynchronous);
            channel=server;
            using var stop=new System.Threading.CancellationTokenSource(60000);
            server.WaitForConnectionAsync(stop.Token).GetAwaiter().GetResult();
        }else{
            var client=new System.IO.Pipes.NamedPipeClientStream(".",id,System.IO.Pipes.PipeDirection.In,
                System.IO.Pipes.PipeOptions.CurrentUserOnly);
            channel=client;
            client.Connect(60000);
            delta=new StreamWriter(Path.Combine(rigDir,batch+"-delta.csv"));
            delta.WriteLine("index,pixels,maximum,aboveOne");
        }
    }
    void SetRigFrame(int i){
        if(i==0){
            Connect();
            hashes=new System.IO.StreamWriter(Path.Combine(rigDir,"paired-"+batch+".txt"));
            hashes.AutoFlush=true;
            for(int k=0;k<9;k++) if((int)Math.Round(60*rig.Duration(k))+1!=KeyCounts[k])
                throw new InvalidOperationException("Duration mismatch "+k);
        }
        int person=i/(Poses*8),sex=person/3,wi=person%3;
        int orient=(i/Poses)%8,t=i%Poses,clip=0;
        while(t>=KeyCounts[clip])t-=KeyCounts[clip++];
        if(i%(Poses*8)==0){
            zoom=aim=street?DefaultZoom:CloseView;rig.FrameForZoom(zoom);
            hideUi=true;closet=false;lighting=0;
            int charm=wi==0?1:wi==1?1-sex:1+sex;
            Wear(HumanLook.FromSlots(sex,sex,wi,charm));
            rig.AuditStyle(0,0);
            rig.ResetSwing();
        }
        motionDir=orient;running=clip==6;
        motionClip=running?1:clip;
        rig.Pose(orient,motionClip,0,running,false,t/60.0);
    }
    void CaptureRealtime(){
        int t=++frameCount-8;
        if(t<0||t%4!=0)return;
        int i=t/4;
        using var frame=GetViewport().GetTexture().GetImage();
        using var shot=frame.GetRegion(street?new Rect2I(632,295,176,198):new Rect2I(502,151,436,444));
        var bytes=shot.GetData();
        var digest=System.Security.Cryptography.SHA256.HashData(bytes);
        hashes.WriteLine(System.Convert.ToHexString(digest));
        if(reference){
            channel.Write(System.BitConverter.GetBytes(i));
            channel.Write(bytes);
        }else{
            peer??=new byte[bytes.Length];
            var index=new byte[4];
            channel.ReadExactly(index);
            if(System.BitConverter.ToInt32(index)!=i)throw new IOException("Pose order");
            channel.ReadExactly(peer);
            if(!bytes.AsSpan().SequenceEqual(peer)){
                int pixels=0,maximum=0,above=0;
                for(int k=0;k<bytes.Length;k+=4){
                    int d=0;
                    for(int j=0;j<4;j++)d=Math.Max(d,Math.Abs(peer[k+j]-bytes[k+j]));
                    if(d>0)pixels++;
                    if(d>1)above++;
                    maximum=Math.Max(maximum,d);
                }
                delta.WriteLine($"{i},{pixels},{maximum},{above}");
            }
        }
        if((i+1)%Poses==0)GD.Print($"Pose {i+1} of {6*8*Poses}");
        if(i+1==6*8*Poses){
            channel.Dispose();delta?.Dispose();hashes.Dispose();GetTree().Quit();return;
        }
        SetRigFrame(i+1);
    }
}
"""
cs.write_text(source.replace('reference=BASE','reference='+str(sys.argv[1]=='base').lower()),encoding='utf8')
print(stage.name,meta['glb'])
