// Knowledge and avatar remain separate sources. This compositor adds a seek-safe editorial camera.
(()=>{'use strict';
 const R=window.KTVRenderer,base=R.render,preload=R.preload,images=new Map(),decoded=new Map(),logos=new WeakMap(),knowledge=document.createElement('canvas'),actor=document.createElement('canvas');
 const clamp=x=>Math.max(0,Math.min(1,x)),mix=(a,b,q)=>a+(b-a)*q,smooth=x=>{const q=clamp(x);return q*q*q*(q*(q*6-15)+10)};
 const brand=(p,role)=>p.scenes.flatMap(s=>s.layers).find(l=>l.exportRole===role)?.src;
 const load=src=>{if(!src)return Promise.reject(Error('缺少品牌底色'));if(!images.has(src))images.set(src,new Promise((resolve,reject)=>{const im=new Image();im.onload=()=>resolve(im);im.onerror=()=>reject(Error('品牌底色读取失败'));im.src=src}));return images.get(src)};
 R.preload=async p=>{await preload(p);if(p.assembly)await Promise.all(['background-opening','background-closing','background'].map(async role=>{const src=brand(p,role);decoded.set(src,await load(src))}))};
 function image(p,role){const im=decoded.get(brand(p,role));if(!im)throw Error('品牌素材尚未就绪');return im}
 function cover(c,im){const scale=Math.max(1280/im.width,720/im.height),w=im.width*scale,h=im.height*scale;c.drawImage(im,(1280-w)/2,(720-h)/2,w,h)}
 function bg(c,p,role){cover(c,image(p,role))}
 function purple(c,p){const im=image(p,'background'),r=p.assembly.backgroundCrop||[.67,.16,.32,.68];c.drawImage(im,im.width*r[0],im.height*r[1],im.width*r[2],im.height*r[3],0,0,1280,720)}
 function logo(c,p,alpha){if(alpha<=.001)return;const im=image(p,'background');let cel=logos.get(im);if(!cel){
  const source=document.createElement('canvas');source.width=1280;source.height=720;cover(source.getContext('2d'),im);
  cel=document.createElement('canvas');cel.width=200;cel.height=66;const g=cel.getContext('2d');g.filter='grayscale(1) contrast(6)';g.drawImage(source,1048,18,200,66,0,0,200,66);logos.set(im,cel);
 }
 // Screen blending preserves the original white brand mark without its old panel background.
 c.save();c.globalAlpha=alpha;c.globalCompositeOperation='screen';c.drawImage(cel,1048,18);c.restore();}
 function ready(canvas){canvas.width=1280;canvas.height=720;return canvas.getContext('2d')}
 function at(p,cut){let global=0;for(const s of p.scenes){if(s.id!==cut.sceneId){global+=s.duration;continue}let local=0;
  if(cut.boundary==='sceneEnd')local=s.duration;
  else if(cut.event){const e=s.layers.find(l=>l.component)?.events?.[cut.event];if(!e)throw Error('运镜语音事件不存在 '+cut.sceneId+' '+cut.event);local=e[cut.edge==='end'?1:0];}
  else if(cut.speech){const pos=s.narration.indexOf(cut.speech);if(pos<0)throw Error('运镜原句已修改 请更新对应镜头锚点');const units=s.audio?.alignment?.units||[];const word=units.find(u=>u.charEnd>pos&&u.charStart<pos+cut.speech.length);if(!word||s.audio.alignment.audioSHA256!==s.audio.sha256)throw Error('运镜需要当前配音的真实语音对齐');local=s.leadIn+word.start;}
  return Math.max(0,global+local+(cut.offset||0));
 }throw Error('运镜镜头不存在 '+cut.sceneId)}
 R.cameraSchedule=p=>(p.assembly.camera?.cuts||[]).map(cut=>({...cut,start:at(p,cut)})).sort((a,b)=>a.start-b.start);
 R.cameraState=(p,time)=>{const cuts=R.cameraSchedule(p);let value=p.assembly.camera?.default==='focus'?1:0,active=null;for(const cut of cuts){if(time<cut.start)break;const target=cut.layout==='focus'?1:0,duration=cut.seconds||.7;if(time<cut.start+duration){value=mix(value,target,smooth((time-cut.start)/duration));active=cut;break}value=target;}
  return {focus:value,mode:value<.0001?'dual':value>.9999?'focus':'transition',active};};
 R.bookend=(canvas,p,which,t=1)=>{const c=ready(canvas);bg(c,p,which==='opening'?'background-opening':'background-closing');if(which==='opening'){
  const title=p.assembly.openingTitle||p.assembly.title||p.title,cut=title.indexOf(' '),chapter=cut<0?'知识点讲解':title.slice(0,cut),name=cut<0?title:title.slice(cut+1);
  c.save();c.globalAlpha=Math.min(1,Math.max(0,t/.3));c.fillStyle='#FFFFFF';c.textBaseline='middle';c.textAlign='left';c.font='600 30px "PingFang SC","Microsoft YaHei",sans-serif';c.fillText(chapter,76,319);c.font='600 32px "PingFang SC","Microsoft YaHei",sans-serif';c.fillText(name,76,371,570);c.restore();
 }return {bookend:which}};
 R.render=(canvas,p,time)=>{if(p.export?.mode!=='composite'||!p.assembly)return base(canvas,p,time);
  const c=ready(canvas),q={...p,export:{...p.export,mode:'knowledge',captions:false}},f=R.locate(p,time),camera=R.cameraState(p,time),z=camera.focus,a=p.assembly.knowledgeRect||[44,100,864,486],b=p.assembly.focusRect||[64,20,1152,648],kr=a.map((v,i)=>mix(v,b[i],z));
  const pad=mix(10,8,z),head=mix(52,8,z),foot=mix(20,8,z),panel=[kr[0]-pad,kr[1]-head,kr[2]+pad*2,kr[3]+head+foot];
  purple(c,p);c.fillStyle='#FFFFFF';c.beginPath();c.roundRect(...panel,mix(22,16,z));c.fill();
  base(knowledge,q,time);c.drawImage(knowledge,...kr);
  const sourceActor=p.assembly.actorRect||[926,152,310,387.5],ar=[sourceActor[0]+480*z,sourceActor[1],sourceActor[2],sourceActor[3]],actorAlpha=1-smooth(z/.62);
  if(actorAlpha>.001){base(actor,{...p,export:{...p.export,mode:'avatar',captions:false}},time);c.save();c.globalAlpha=actorAlpha;c.drawImage(actor,...ar);c.fillStyle='#FFFFFF';c.textAlign='center';c.textBaseline='middle';c.font='600 23px "PingFang SC","Microsoft YaHei",sans-serif';c.fillText(p.profile?.character?.name||'曦曦',ar[0]+ar[2]/2,584);c.restore();}
  const headerAlpha=1-smooth(z/.32);if(headerAlpha>.001){c.save();c.globalAlpha=headerAlpha;c.fillStyle='#2B2420';c.font='600 21px "PingFang SC","Microsoft YaHei",sans-serif';c.textAlign='left';c.textBaseline='middle';c.fillText(p.assembly.title||p.title,panel[0]+24,panel[1]+25,kr[2]-28);c.restore();}logo(c,p,headerAlpha);
  let caption=null,captionBox=null;const captionY=p.assembly.captionY||698,fontSize=p.assembly.captionFontSize||29;
  if(p.export.captions!==false){const cue=f.s.audio?.cues?.find(x=>f.t>=f.s.leadIn+x.start&&f.t<f.s.leadIn+x.end);if(cue){caption=R.cleanCaption(cue.displayText||cue.text);c.save();c.font=`600 ${fontSize}px "LemoJost","PingFang SC","Microsoft YaHei",sans-serif`;c.textAlign='center';c.textBaseline='middle';c.fillStyle='#FFFFFF';c.shadowColor='rgba(18,0,45,.5)';c.shadowBlur=3;c.shadowOffsetY=1;c.fillText(caption,640,captionY,1130);const width=Math.min(1130,c.measureText(caption).width);captionBox=[640-width/2,captionY-fontSize*.62,width,fontSize*1.24];c.restore();}}
  window.KTV_COMPOSITE_FRAME={scene:f.s.id,time,mode:camera.mode,focus:z,knowledgeRect:kr,panelRect:panel,actorRect:ar,actorAlpha,caption,captionY,captionBox};return f;
 };
 R.outputDuration=p=>R.total(p)+(p.export?.mode==='composite'&&p.assembly?(p.assembly.openingSeconds||0)+(p.assembly.closingSeconds||0):0);
 R.outputOffset=p=>p.export?.mode==='composite'&&p.assembly?(p.assembly.openingSeconds||0):0;
 R.renderOutput=(canvas,p,t)=>{if(p.export?.mode!=='composite'||!p.assembly)return R.render(canvas,p,t);const opening=p.assembly.openingSeconds||0,body=R.total(p);if(t<opening)return R.bookend(canvas,p,'opening',t);if(t>=opening+body)return R.bookend(canvas,p,'closing',t-opening-body);return R.render(canvas,p,t-opening)};
})();
