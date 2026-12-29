module.exports=function(read,save,copy) {
  const common={rosa:read('rosa/frames'),fx:{},files:[]};
  for (const file of Object.keys(common.rosa.files))
    common.files.push(copy('rosa/'+file));
  // The artist's exact weapon rotations and planted boot frames only ship
  // inside the offline viewer. Extract the PNGs without running its scripts.
  const viewer=require('node:fs').readFileSync('material/rosa/test.html','utf8');
  const files=JSON.parse(viewer.match(/const files=(\{.*?\}), config=/)[1]);
  common.angles=JSON.parse(viewer.match(/, angles=(\{.*?\});/)[1]);
  for(const key of ['angles','contact']) {
    const bytes=Buffer.from(files[key].split(',')[1],'base64');
    common.files.push(copy('rosa/'+key+'.png',bytes));
  }
  const shots=read('fx-shots/effects').effects;
  for (const [key,v] of Object.entries(shots)) {
    if(!key.includes('plus') && (/^(pistol|shotgun|hmg|rocket|laser|sniper|grenade|flame)_(muzzle|flight|iron|soft|trail|middle|start|end)$/.test(key)
        || ['bounce','foe_rifle'].includes(key))) {
      common.fx[key]={...v,file:copy('fx-shots/'+v.file)};
    }
  }
  const blast=read('fx-blasts/effects');
  for (const key of ['blast_crate','blast_car','blast_machine','blast_boss_a','splash_small',
      'wade','dust_land','melee_straight','dash_rosa','smoke_small','sparks']) {
    common.fx[key]={...blast[key],file:copy('fx-blasts/'+blast[key].file)};
  }
  common.files.push(...Object.values(common.fx).map(v=>v.file));
  save('common','Walk.common='+JSON.stringify(common));

  const troops=[
    'rifleman sergeant diver shield grenadier',
    'rifleman sergeant shield bazooka gun-crew',
    'rifleman diver flamer grenadier shield',
    'rifleman sergeant shield grenadier bazooka gun-crew',
    'rifleman sergeant shield grenadier bazooka flamer',
    'rifleman parachute sergeant grenadier gun-crew',
    'rifleman shield bazooka flamer gun-crew',
    'rifleman sergeant shield bazooka gun-crew flamer'
  ];
  const motors=[
    [['gun-boat',2710,314],['light-tank',5590,288]],
    [['half-track',1150,304],['light-tank',5890,304]],
    [['steam-walker',1240,304],['fixed-gun',5650,288]],
    [['fixed-gun',1690,256],['transport',5540,142]],
    [['mortar-car',1040,288],['steam-walker',4770,288]],
    [['fighter',1190,108],['transport',4640,149]],
    [['half-track',1140,288],['light-tank',2840,304],['fixed-gun',5750,240]],
    [['steam-walker',2850,304],['half-track',5380,304]]
  ];
  const bosses=[
    [['sea-dog',4251,288],['iron-crab',6720,288]],
    [['twin-car',4490,304],['gate-breaker',6780,304]],
    [['walkers',4290,288],['mud-turtle',6720,288]],
    [['roof-twins',3490,256],['black-plough',6830,256]],
    [['warden-digger',4330,272],['hundred-feet',6315,288]],
    [['red-kestrel',5550,145],['still-cloud',6750,280]],
    [['light-gun',4752,288],['four-generals',6770,304]],
    [['guard-captain',4805,304],['iron-crown',6390,330]]
  ];
  const units={};
  for(const dir of ['soldiers-a','soldiers-b']) {
    const manifest=read(dir+'/frames');
    for(const [key,s] of Object.entries(manifest.soldiers)) {
      units[key]={file:dir+'/'+(s.image||s.file),origin:s.origin||manifest.origin,animations:s.animations};
    }
  }
  const machines=read('machines/frames').machines;
  return function cast(level) {
    const i=level.id-1, files=[];
    const use=file=>{ files.push(copy(file));return file; };
    level.soldiers={};
    for(const k of troops[i].split(' ')) {
      level.soldiers[k]=units[k]; use(units[k].file);
    }
    level.machines=motors[i].map(([key,x,y])=>{
      const {png,cell,columns,origin,animations}=machines[key];
      return {key,x,y,cell,columns,origin,animations,file:use('machines/'+png)};
    });
    level.bosses=bosses[i].map(([key,x,y])=>{
      const file=(i<4?'boss-a/':'boss-b/')+key;
      const b=read(file+'-parts');
      const parts=b.parts.sort((a,b)=>(a.z??a.order)-(b.z??b.order))
        .map(p=>({rect:p.rect,xy:p.position||p.xy,motion:p.motion}));
      return {key,x,y,size:b.canvas||b.size,parts,atlas:use(file+'-parts.png'),
        states:['','-worn','-wreck'].map(state=>use(file+state+'.png'))};
    });
    level.castFiles=files;
  };
};
