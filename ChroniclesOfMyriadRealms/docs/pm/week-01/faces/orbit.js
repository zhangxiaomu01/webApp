// Synchronized views from native Blender frames. No 2D deformation or frame synthesis.
'use strict';
(()=>{
  const video=$('orbit'), roster=[...ids,'F00','M00'];
  const slider=$('orbitAngle');
  let on=false, pairIds=[], desired=45, busy=false, info='';
  const canvases=['alink','blink'].map(key=>{
    const tile=document.createElement('canvas');
    tile.width=tile.height=600;
    tile.hidden=true;
    $(key).after(tile);
    return tile;
  });
  const current=()=>Math.floor(video.currentTime*20+0.001);
  function show(){
    if(!on||busy||video.readyState<2||current()!==desired)return;
    const degree=2*(45-desired);
    $('bearing').textContent=degree?(degree>0?'右 ':'左 ')+Math.abs(degree)+'°':'正面';
    canvases.forEach((tile,index)=>{
      const slot=roster.indexOf(pairIds[index]);
      tile.getContext('2d').drawImage(video,(slot%5)*600,Math.floor(slot/5)*600,600,600,0,0,600,600);
      tile.hidden=false;
      tile.setAttribute('aria-label',label(pairIds[index])+' '+$('bearing').textContent);
      $((index?'b':'a')+'link').hidden=true;
    });
  }
  function seek(){
    if(!on||busy)return;
    if(video.readyState>=2&&current()===desired){show();return}
    $('bearing').textContent='读取中';
    busy=true;
    if(video.readyState===0)video.load();
    else video.currentTime=(desired+.5)/20;
  }
  video.onloadedmetadata=()=>{video.currentTime=(desired+.5)/20};
  video.onseeked=()=>{busy=false;seek()};
  video.onloadeddata=()=>{if(!video.seeking){busy=false;seek()}};
  function stop(){
    on=false;
    mark($('rotate'),false);
    $('turntable').hidden=true;
    for(const tile of canvases)tile.hidden=true;
    $('alink').hidden=$('blink').hidden=false;
  }
  video.onerror=()=>{
    stop();
    $('rotate').disabled=true;
    $('rotate').textContent='浏览器不支持转看';
    pair();
  };
  $('dialog').addEventListener('close',stop);
  $('pairViews').addEventListener('click',e=>{if(e.target.closest('button'))stop()},true);
  document.addEventListener('pair-updated',e=>{
    pairIds=e.detail.ids;info=e.detail.info;
    if(on){
      reflect('pairViews','');
      $('explanation').textContent=info+'　固定俯角 20°，每 2° 取一张 Blender 渲染。用滑块转动视角。';
      seek();
    }
  });
  function turn(d){
    slider.value=String(d);
    desired=45-Number(slider.value)/2;
    seek();
  }
  slider.oninput=()=>turn(slider.value);
  $('turnLeft').onclick=()=>turn(Number(slider.value)-2);
  $('turnRight').onclick=()=>turn(Number(slider.value)+2);
  $('straight').onclick=()=>turn(0);
  $('rotate').onclick=()=>{
    if(on){stop();pair();return}
    on=true;slider.value='0';desired=45;
    mark($('rotate'),true);$('turntable').hidden=false;
    pair();
  };
})();
