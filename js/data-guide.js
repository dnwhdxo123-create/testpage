(() => {
  'use strict';
  const lab=document.querySelector('.data-lab');if(!lab)return;
  const tabs=[...lab.querySelectorAll('[role="tab"]')],panels=[...lab.querySelectorAll('[role="tabpanel"]')];
  const scene=lab.querySelector('.data-lab-stage');
  const questions=['데이터를 코드로<br>계산할 수 있을까요?','필요한 데이터만<br>찾아볼 수 있을까요?','숫자 속 변화를<br>설명할 수 있을까요?','처음 보는 데이터도<br>잘 예측할 수 있을까요?','배운 내용을<br>결과물로 남겨볼까요?'];
  const tokens=['Python','SQL','Pandas · 차트','Machine Learning','My Project'];
  function activate(index,focus=false){tabs.forEach((tab,i)=>{tab.setAttribute('aria-selected',String(i===index));tab.tabIndex=i===index?0:-1;panels[i].hidden=i!==index;});scene.dataset.activeStage=String(index);lab.querySelector('[data-lab-question]').innerHTML=questions[index];lab.querySelector('[data-lab-token]').textContent=tokens[index];lab.querySelector('[data-lab-counter]').textContent='STEP 0'+(index+1)+' / 05';if(focus)tabs[index].focus();}
  tabs.forEach((tab,index)=>{tab.addEventListener('click',()=>activate(index));tab.addEventListener('keydown',event=>{let next;if(event.key==='ArrowRight')next=(index+1)%tabs.length;else if(event.key==='ArrowLeft')next=(index-1+tabs.length)%tabs.length;else if(event.key==='Home')next=0;else if(event.key==='End')next=tabs.length-1;else return;event.preventDefault();activate(next,true);});});
})();
