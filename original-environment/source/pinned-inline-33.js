
// Bundled from WORLD_NEXT_P4_AUDIO.js
// Procedural audio, started only by a user gesture and muted until a volume is chosen.
function createWorldNextAudio(){
 let context,master,engine,engineGain,noiseGain,filter,lastMode='';
 const pitches={arc:48,nexus01:69,manta:51,fractal01:42,prism03:84};
 function init(){
  if(context)return;
  const Audio=window.AudioContext||window.webkitAudioContext;
  if(!Audio)return;
  context=new Audio();master=context.createGain();master.gain.value=0;master.connect(context.destination);
  engine=context.createOscillator();engine.type='triangle';engineGain=context.createGain();engineGain.gain.value=.15;
  engine.connect(engineGain).connect(master);engine.start();
  const buffer=context.createBuffer(1,context.sampleRate*2,context.sampleRate),data=buffer.getChannelData(0);
  let previous=0;for(let i=0;i<data.length;i++){previous=.62*previous+.38*(Math.random()*2-1);data[i]=previous;}
  const noise=context.createBufferSource();noise.buffer=buffer;noise.loop=true;
  filter=context.createBiquadFilter();filter.type='lowpass';noiseGain=context.createGain();noiseGain.gain.value=0;
  noise.connect(filter).connect(noiseGain).connect(master);noise.start();
 }
 addEventListener('pointerdown',()=>{init();if(context?.state==='suspended')context.resume().catch(()=>{});});
 function pulse(frequency,end,duration,volume){
  const t=context.currentTime,o=context.createOscillator(),gain=context.createGain();
  o.type='triangle';o.frequency.setValueAtTime(frequency,t);o.frequency.exponentialRampToValueAtTime(end,t+duration);
  gain.gain.setValueAtTime(volume,t);gain.gain.exponentialRampToValueAtTime(.001,t+duration);
  o.connect(gain).connect(master);o.start(t);o.stop(t+duration);
 }
 function tick(volume,state,weather,thunder){
  if(!context||context.state!=='running')return;
  const t=context.currentTime,mode=state.mode,wet=mode==='dive';
  master.gain.setTargetAtTime(state.hidden||document.hidden?0:volume*.32,t,.08);
  engine.frequency.setTargetAtTime((pitches[state.vehicle]||55)+Math.abs(state.speed)*(mode==='air'?4:2.8)+(wet?-15:0),t,.11);
  engineGain.gain.setTargetAtTime(wet?.09:.12+Math.min(.16,Math.abs(state.speed)*.004),t,.13);
  filter.frequency.setTargetAtTime(wet?210:weather==='rain'||weather==='storm'?2100:970,t,.16);
  noiseGain.gain.setTargetAtTime(wet?.25:['rain','storm','sand'].includes(weather)?.17:mode==='air'?.085:.018,t,.16);
  const target=state.transition?'transform':mode;
  if(lastMode&&lastMode!==target&&volume>0&&!state.hidden)pulse(162,67,.39,.22);
  if(thunder&&volume>0)pulse(73,28,.89,.4);
  lastMode=target;
 }
 return {tick,mute(){if(context)master.gain.setTargetAtTime(0,context.currentTime,.06);}};
}

