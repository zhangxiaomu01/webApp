// Each plate uses the original image. Quadrant numbers are row-major.
// Areas are walkable rectangles, in logical 1600 × 900 foot coordinates.
window.tourPlaces = (() => {
  const region = ['灰汀庄园','桦村','苇村','石堤村']
  const floor = (y,x=85,r=1515) => [[x,y,r,850]]
  const spots = [
    ['manor','前庭',0,'estate0',floor(681,410,1290),142],
    // Heights use door clearances, work surfaces and single beds as local references.
    ['hall','门厅',0,'hall',floor(630),244],
    ['dining','餐厅',0,'estate2',floor(650,145,1450),288],
    ['kitchen','厨房',0,'estate3',[[196,582,1170,840],[165,690,1500,850]],314],
    ['study','书房',0,'rooms0',floor(635,142,1430),310],
    ['east','东翼',0,'bells0',floor(530),306],
    ['servants','仆役楼',0,'lodging0',floor(616,154,1446),282],
    ['yard','后院',0,'rooms2',[[90,638,1510,860],[734,524,1240,690]],169],
    ['tower','渡运钟楼',0,'tower',floor(545,148,1445),230],
    ['school','学校',1,'rooms3',[[95,600,1510,850],[661,402,997,645]],227],
    ['deyaHouse','黛娅家',1,'village0',[[165,714,1385,830],[320,688,1010,735]],207],
    ['workshop','木工作坊',1,'village1',[[122,660,1475,850],[442,575,878,700]],249],
    ['shore','湖岸',1,'bells3',floor(600,115,1430),188],
    ['clinic','诊所',2,'lodging2',floor(492,148,1459),240],
    ['reeds','苇场',2,'village3',[[397,499,1530,845],[98,620,455,845]],183],
    ['cart','奶车棚',2,'docks0',floor(628,106,1511),195],
    ['dorm','渡工宿舍',3,'lodging1',floor(586,144,1453),250],
    ['office','值班房',3,'lodging3',floor(492,133,1480),246],
    ['pier','西浮桥',3,'pier',floor(569),196]
  ]
  const special = {
    'east1':['east',[[65,787,1530,857],[748,485,852,825]],218],
    'east2':['bells1',floor(532),306],
    'school1':['docks3',[[278,618,1250,742],[436,690,1125,846]],186],
    'clinic2':['bells2',floor(610,150,1410),229]
  }
  function scene(id,t){
    const [key,name,area,...base] = spots.find(([k])=>k===id)
    const [plate,areas,h] = special[id+t] || base
    const [l,top,r,bottom] = areas[0]
    const y = Math.round(top+(bottom-top)*.28)
    const positions = [[l+(r-l)*.72,y],[l+(r-l)*.29,y+10]]
    if(id==='hall') positions.splice(0,2,[1283,788],[320,788])
    if(id==='servants') positions.splice(0,2,[455,698],[940,707])
    if(id==='east' && t===1) positions.splice(0,2,[1150,819],[804,509])
    if(id==='school' && t===1) positions.splice(0,2,[1050,637],[580,675])
    if(id==='deyaHouse' && t===2) positions.splice(0,2,[963,716],[1092,740])
    if(id==='manor')positions[0]=[1114,724]
    return {id:key,name,area,plate,areas,h,positions,spawn:[(l+r)/2,bottom-27]}
  }
  const base='assets/concepts/grey-manor/v02/'
  const sheets = {
    idle:[base+'01-eli.png',2172,724],folk:[base+'03-village.png',2172,724],heirs:[base+'02-heirs-c.png',2172,724],
    stride:['assets/demo/stride.png',2172,724],depth:['assets/demo/depth.png',2172,724],
    dock:['assets/demo/dockhands.png',1774,887],town:['assets/tour/town.png',2172,724],workers:['assets/tour/workers.png',2172,724]
  }
  const sprites={
    ruben:['town',270,6,295,714],beth:['town',645,20,379,700],otto:['town',1061,0,444,720],mia:['town',1580,22,320,698],
    anna:['workers',369,0,267,719],lida:['workers',866,39,393,680],nell:['workers',1463,0,329,719],tao:['dock',231,14,448,868],
    nora:['heirs',119,60,247,623],finn:['heirs',496,50,354,634],lucy:['heirs',963,61,288,623],konrad:['heirs',1345,49,300,635],simon:['heirs',1790,55,258,629],
    marta:['folk',421,23,295,690],deya:['folk',851,6,451,707],pip:['folk',1471,154,277,562]
  }
  ;[
    ['idle',[[320,45,288,625],[817,45,272,625],[1341,45,288,625],[1869,45,250,625]]],
    ['stride',[[289,42,398,631],[809,45,390,627],[1350,45,390,627],[1878,45,394,627]]],
    ['depth',[[305,40,292,642],[790,40,294,642],[1347,40,300,642],[1869,40,298,642]]]
  ].forEach(([sheet,frames])=>frames.forEach(([x,y,w,h],i)=>sprites[sheet+i]=[sheet,x-w/2,y,w,h]))
  function sprite(el,id,height){
    if(el.dataset.sprite===id+height)return
    const [name,x,y,w,h]=sprites[id], [file,sw,sh]=sheets[name], k=height/h
    Object.assign(el.style,{width:w*k+'px',height:height+'px',backgroundImage:'url("'+file+'")',
      backgroundSize:sw*k+'px '+sh*k+'px',backgroundPosition:(-x*k)+'px '+(-y*k)+'px'})
    el.dataset.sprite=id+height
  }
  return {spots,region,scene,sprite}
})()
