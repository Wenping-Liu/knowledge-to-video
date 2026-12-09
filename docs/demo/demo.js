'use strict';const $=id=>document.getElementById(id),keys=['userType','grade','topic','subject','purpose','material','voice','agent','avatar','background','length','output'];
const voices={qwen:'Qwen3-TTS 1.7B CustomVoice Serena，本地生成',azure:'Microsoft Azure zh-CN-XiaoxiaoNeural，先配置本机账号与云调用许可',breeze:'BreezeBlue同步API：使用我提供的Voice ID，API Key在终端隐藏输入，先试听再生成；也支持音频导入',import:'导入我已授权使用的配音'};
function value(){return Object.fromEntries(keys.map(k=>[k,k==='avatar'?$(k).checked:$(k).value]))}
function build(){const q=value(),names=[...$('files').files].map(f=>f.name);$('voiceNote').textContent=voices[q.voice];$('prompt').value=`请使用 $knowledge-to-video，为${q.userType}制作知识点讲解视频。

学科：${q.subject}
学段：${q.grade}
知识点：${q.topic}
用途：${q.purpose}
每知识点时长：${q.length}
资料：${q.material||'先读取我提供的教材或导学单'}
附件文件名：${names.join('、')||'原始文件另行提供'}
宿主：${q.agent}
声音：${voices[q.voice]}
人物：${q.avatar?'使用我提供的已授权动态人物和嘴型素材；按当前配音同步；缺素材先说明，静态PNG不能算完成':'本次明确不需要人物，交付记录注明省略人物'}
背景：${q.background==='ppt'?'使用我提供的开头、正文、结尾PPT底图，不叠加其他机构标识':'无机构标识纯色，不加载公司底图或标识'}
输出目录：${q.output}

先核验导学单，合并零散知识，再写连续讲稿与逐句分镜。引入问好、说明学什么；流程先总览步骤，再明确逐步解释，最后同序回顾。术语先解释，概念首次正式讲解显示短定义。直接讲知识，不做教材来源报幕，不展开已另录的实践操作。
采用Mid-century Cartoon连续物件动画，动作丰富、利落、流畅，按真实配音驱动，避免PPT翻页与装饰循环。知识画面默认不烧录旁白字幕；短句无标点字幕用于合成及独立SRT。
每知识点独立交付完整合成MP4，包含课次及知识点片头、${q.avatar?'动态人物引入、':''}知识动画、当前配音、短字幕、背景、${q.avatar?'人物总结':'内容总结'}和片尾。引入双栏、主体放大知识画面、回顾切回，背景铺满，无黑色字幕框和游离线条。
课程入口首屏选择知识点并点击“导出当前知识点视频 MP4”，每次下载选中知识点，不拼成整课。另交可编辑HTML、纯知识动画、${q.avatar?'透明人物轨、':''}正文及合成SRT与来源。改稿或换音频后重新校准动作、口型、字幕和运镜，旧导出缓存失效。先完成一支完整样片；云声音需我先配置并允许调用。`;return q}
function download(name,data,type){const url=URL.createObjectURL(new Blob([data],{type})),a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)}
$('briefForm').onsubmit=e=>{e.preventDefault();build();$('message').textContent='任务已生成，请连同原始资料一起发给智能体。'};$('briefForm').onchange=build;$('briefForm').oninput=build;
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText($('prompt').value);$('message').textContent='任务已复制'}catch{$('prompt').select();document.execCommand('copy');$('message').textContent='已选择任务文字，可复制或下载TXT'}};
$('saveBrief').onclick=()=>download('knowledge-to-video-task.json',JSON.stringify({schemaVersion:1,...build()},null,2),'application/json');$('downloadPrompt').onclick=()=>download('制作任务.txt',$('prompt').value,'text/plain;charset=utf-8');
$('loadBrief').onchange=async e=>{try{const q=JSON.parse(await e.target.files[0].text());if(q.schemaVersion!==1)throw Error('配置版本不支持');for(const k of keys){if(k==='avatar')$(k).checked=q[k]===true;else if(typeof q[k]==='string')$(k).value=q[k]}build();$('message').textContent='配置已恢复；请另外选择原始材料'}catch(e){$('message').textContent=e.message}};build();
