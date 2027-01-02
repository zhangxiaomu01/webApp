'use strict';
(()=>{
  const movie=$('movie'), all=[...ids,'F00','M00'];
  const frameOf=t=>Math.max(0,Math.min(299,Math.floor(t*30+0.001)));
  let visible=0, wanted=0, failed=false, mirror=false;
  const render=()=>{
    if(movie.readyState<2||failed)return;
    for(const [source,target] of [['from','first'],['to','second']]){
      const i=all.indexOf($(mirror?'to':source).value);
      $(target).getContext('2d').drawImage(movie,i%5*320,Math.floor(i/5)*384,320,384,0,0,320,384);
    }
  };
  const paint=t=>{
    visible=frameOf(t);wanted=visible;
    $('scrub').value=String(visible);
    $('tc').textContent=(visible/30).toFixed(2)+' s';
    $('frame').textContent='第 '+visible+' 帧';
    render();
  };
  function seek(n){
    movie.pause();
    wanted=Math.max(0,Math.min(299,n));
    $('scrub').value=String(wanted);
    movie.currentTime=(wanted+.5)/30;
  }
  function note(){
    if(failed)return;
    const l=$('from').value,r=$('to').value;
    $('from').disabled=mirror;
    mark($('mirror'),mirror);
    $('mirror').textContent=mirror?'还原左图':'左图切到右图';
    $('pairStatus').textContent=mirror?'两侧暂时都显示 '+r:l===r?'两侧选中了同一款。':
        gender(l)!==gender(r)?'跨性别比较，眉眼和肩饰也会变化。':l+' 与 '+r+' 同步对照';
    render();
  }
  $('mirror').onclick=()=>{mirror=!mirror;note()};
  for(const side of ['from','to']){
    for(const id of side==='from'?people:ids)$(side).add(new Option(label(id),id));
    $(side).onchange=()=>{
      if(side==='to'&&isOld($('from').value))$('from').value=old($('to').value);
      note();
    };
  }
  $('from').value='F01';$('to').value='F05';
  note();
  document.addEventListener('select-face',event=>{
    if(failed)return;
    $('to').value=event.detail;
    if(isOld($('from').value))$('from').value=old(event.detail);
    else if($('from').value===event.detail||gender($('from').value)!==gender(event.detail))
      $('from').value=event.detail[0]+(event.detail.endsWith('01')?'02':'01');
    note();
  });
  $('play').onclick=()=>movie.paused?movie.play():movie.pause();
  $('before').onclick=()=>seek((movie.paused?wanted:visible)-1);
  $('after').onclick=()=>seek((movie.paused?wanted:visible)+1);
  $('slow').onclick=()=>{
    movie.playbackRate=movie.playbackRate===1 ? .5 : 1;
    mark($('slow'),movie.playbackRate===.5);
  };
  $('scrub').oninput=()=>seek(Number($('scrub').value));
  for(const [n,caption] of [[0,'正面'],[44,'左转'],[70,'往左走'],[138,'右转'],[161,'往右走']]){
    $('cuts').append(button(caption,()=>seek(n)));
  }
  function refresh(){
    if(movie.paused||failed)return;
    if(!movie.seeking)paint(movie.currentTime);
    requestAnimationFrame(refresh);
  }
  movie.onplay=()=>{$('play').textContent='暂停';refresh()};
  movie.onpause=()=>{$('play').textContent=movie.ended?'重播':'播放';if(!movie.seeking)paint(movie.currentTime)};
  movie.onended=()=>{$('play').textContent='重播';paint(movie.currentTime)};
  movie.onloadeddata=movie.onseeked=()=>paint(movie.currentTime);
  function fallback(){
    failed=true;
    $('reelInfo').textContent='当前浏览器无法播放本地 H.264 文件。可用系统播放器打开完整实录，或在上方查看各个方向的静帧。';
    for(const b of $('walkthrough').querySelectorAll('button,select,input'))b.disabled=true;
    for(const [target,id] of [['first','F01'],['second','F05']]){
      const pic=image('inspect',id,'实景放大');
      pic.onload=()=>$(target).getContext('2d').drawImage(pic,0,0);
    }
  }
  movie.onerror=fallback;
  if(movie.error)fallback();
  else if(movie.readyState>=2)paint(movie.currentTime);
})();
