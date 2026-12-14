(function(){
"use strict";
const LOCALE_URL="data/site-locales.json";
const RTL=new Set(["ar","he"]);
let localeData=null, activeLanguage="id", observer=null;
const THEME_KEY="biieh-site-theme", LANG_KEY="biieh-site-language";
const $=(id)=>document.getElementById(id);
function getSaved(key,fallback){try{return localStorage.getItem(key)||fallback}catch(e){return fallback}}
function save(key,value){try{localStorage.setItem(key,value)}catch(e){}}
function dictionaryFor(code){
 const out={};
 if(!localeData)return out;
 const keys=localeData.keys||[];
 const table=localeData.translations?.[code]||localeData.translations?.id||[];
 keys.forEach((key,i)=>{if(table[i])out[key]=table[i]});
 return out;
}
function sourceOf(span){return span.getAttribute("data-i18n-source")||span.textContent}
function translateTextNode(node,dict){
 if(!node||!node.parentElement)return;
 const parent=node.parentElement;
 if(parent.closest("script,style,noscript,textarea,option,[data-no-i18n],.site-tools,.i18n-text"))return;
 const raw=node.nodeValue||"", trimmed=raw.trim();
 if(!trimmed||!Object.prototype.hasOwnProperty.call(dict,trimmed))return;
 const leading=(raw.match(/^\s*/)||[""])[0], trailing=(raw.match(/\s*$/)||[""])[0];
 const span=document.createElement("span");
 span.className="i18n-text";
 span.setAttribute("data-i18n-source",trimmed);
 span.textContent=dict[trimmed];
 if(leading)parent.insertBefore(document.createTextNode(leading),node);
 parent.insertBefore(span,node);
 if(trailing)parent.insertBefore(document.createTextNode(trailing),node);
 parent.removeChild(node);
}
function localizeRoot(root,dict){
 const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
 const nodes=[];
 while(walker.nextNode())nodes.push(walker.currentNode);
 nodes.forEach(n=>translateTextNode(n,dict));
}
function refreshTranslatedSpans(dict){
 document.querySelectorAll(".i18n-text").forEach(span=>{
  const source=sourceOf(span);
  if(dict[source])span.textContent=dict[source];
 });
}
function addTools(){
 const header=document.querySelector("header.nav, header.navbar, .nav");
 if(!header||$("site-tools"))return;
 const wrap=document.createElement("div");
 wrap.className="site-tools";
 wrap.id="site-tools";
 wrap.setAttribute("data-no-i18n","true");
 wrap.innerHTML='<label class="language-label" for="site-language">Language</label><select id="site-language" aria-label="Select website language"></select><button class="theme-toggle" id="site-theme-toggle" type="button" aria-pressed="false"><span class="theme-icon" aria-hidden="true">☀</span><span class="theme-label">Mode Pagi</span></button>';
 header.appendChild(wrap);
 const select=$("site-language");
 localeData.languages.forEach(language=>{
  const option=document.createElement("option");
  option.value=language.code;
  option.textContent=language.native;
  select.appendChild(option);
 });
 select.addEventListener("change",()=>applyLanguage(select.value,true));
 $("site-theme-toggle").addEventListener("click",()=>setTheme(document.body.dataset.siteTheme==="night"?"day":"night",true));
}
function setTheme(theme,persist){
 const night=theme==="night";
 document.body.dataset.siteTheme=night?"night":"day";
 const button=$("site-theme-toggle");
 if(button){
  button.setAttribute("aria-pressed",night?"true":"false");
  button.querySelector(".theme-icon").textContent=night?"☾":"☀";
  const labels=dictionaryFor(activeLanguage);
  button.querySelector(".theme-label").textContent=labels[night?"Mode Malam":"Mode Pagi"]|| (night?"Mode Malam":"Mode Pagi");
 }
 if(persist)save(THEME_KEY,night?"night":"day");
}
function applyLanguage(code,persist){
 if(!localeData)return;
 activeLanguage=localeData.languages.some(x=>x.code===code)?code:"id";
 const lang=localeData.languages.find(x=>x.code===activeLanguage)||localeData.languages[0];
 const dict=dictionaryFor(activeLanguage);
 document.documentElement.lang=activeLanguage==="zh"?"zh-CN":activeLanguage;
 document.documentElement.dir=RTL.has(activeLanguage)?"rtl":"ltr";
 document.body.dataset.siteLanguage=activeLanguage;
 const select=$("site-language");if(select)select.value=activeLanguage;
 refreshTranslatedSpans(dict);
 localizeRoot(document.body,dict);
 const titleMap={
  "index.html":{"id":"BIIEH | Buton Integrated Industrial & Energy Hub","en":"BIIEH | Buton Integrated Industrial & Energy Hub","de":"BIIEH | Integrierter Industrie- und Energiehub Buton","fr":"BIIEH | Pôle industriel et énergétique intégré de Buton","es":"BIIEH | Centro Industrial y Energético Integrado de Buton","pt":"BIIEH | Hub Industrial e Energético Integrado de Buton","ar":"BIIEH | مركز بوتون الصناعي والطاقة المتكامل","he":"BIIEH | מרכז התעשייה והאנרגיה המשולב בבוטון","zh":"BIIEH | Buton综合工业与能源中心","ja":"BIIEH | ブトン統合産業・エネルギーハブ","ko":"BIIEH | 부톤 통합 산업·에너지 허브","hi":"BIIEH | बुटोन एकीकृत औद्योगिक एवं ऊर्जा केंद्र","ru":"BIIEH | Интегрированный промышленно-энергетический центр Бутон"},
  "investment-dashboard.html":{"id":"Dashboard Proyek & Investasi | BIIEH","en":"Project & Investment Dashboard | BIIEH","de":"Projekt- und Investitionsdashboard | BIIEH","fr":"Tableau de bord projet et investissement | BIIEH","es":"Panel de proyecto e inversión | BIIEH","pt":"Painel de Projeto e Investimento | BIIEH","ar":"لوحة المشروع والاستثمار | BIIEH","he":"לוח פרויקט והשקעות | BIIEH","zh":"项目与投资仪表板 | BIIEH","ja":"プロジェクト・投資ダッシュボード | BIIEH","ko":"프로젝트·투자 대시보드 | BIIEH","hi":"परियोजना एवं निवेश डैशबोर्ड | BIIEH","ru":"Панель проекта и инвестиций | BIIEH"},
  "project-delivery.html":{"id":"Kerangka Pelaksanaan Proyek | BIIEH","en":"Project Delivery Framework | BIIEH","de":"Projektumsetzungsrahmen | BIIEH","fr":"Cadre de mise en œuvre du projet | BIIEH","es":"Marco de ejecución del proyecto | BIIEH","pt":"Estrutura de execução do projeto | BIIEH","ar":"إطار تنفيذ المشروع | BIIEH","he":"מסגרת ביצוע הפרויקט | BIIEH","zh":"项目实施框架 | BIIEH","ja":"プロジェクト実行フレームワーク | BIIEH","ko":"프로젝트 실행 프레임워크 | BIIEH","hi":"परियोजना कार्यान्वयन ढाँचा | BIIEH","ru":"Рамочная модель реализации проекта | BIIEH"},
  "project-control.html":{"id":"Dashboard Kendali Proyek | BIIEH","en":"Project Control Dashboard | BIIEH","de":"Projektsteuerungsdashboard | BIIEH","fr":"Tableau de contrôle du projet | BIIEH","es":"Panel de control del proyecto | BIIEH","pt":"Painel de controle do projeto | BIIEH","ar":"لوحة التحكم بالمشروع | BIIEH","he":"לוח בקרת פרויקט | BIIEH","zh":"项目控制仪表板 | BIIEH","ja":"プロジェクト管理ダッシュボード | BIIEH","ko":"프로젝트 관리 대시보드 | BIIEH","hi":"परियोजना नियंत्रण डैशबोर्ड | BIIEH","ru":"Панель управления проектом | BIIEH"}
 };
 const page=(location.pathname.split("/").pop()||"index.html");
 const localizedTitle=titleMap[page]?.[activeLanguage];
 if(localizedTitle)document.title=localizedTitle;
 const labels=dictionaryFor(activeLanguage);
 const langLabel=$("site-tools")?.querySelector(".language-label");
 if(langLabel)langLabel.textContent=labels.Bahasa||"Language";
 const theme= getSaved(THEME_KEY,"day");
 setTheme(theme,false);
 if(persist)save(LANG_KEY,activeLanguage);
}
function startObserver(){
 if(observer||!document.body)return;
 observer=new MutationObserver(records=>{
  if(!localeData)return;
  const dict=dictionaryFor(activeLanguage);
  records.forEach(record=>record.addedNodes.forEach(node=>{
   if(node.nodeType===Node.TEXT_NODE)translateTextNode(node,dict);
   else if(node.nodeType===Node.ELEMENT_NODE&&!node.closest(".site-tools"))localizeRoot(node,dict);
  }));
 });
 observer.observe(document.body,{childList:true,subtree:true});
}
function init(){
 addTools();
 const savedLang=getSaved(LANG_KEY,"id");
 applyLanguage(savedLang,false);
 setTheme(getSaved(THEME_KEY,"day"),false);
 startObserver();
}
fetch(LOCALE_URL,{cache:"no-cache"}).then(r=>{if(!r.ok)throw new Error("Locale file unavailable");return r.json()})
 .then(data=>{localeData=data;if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init,{once:true});else init();})
 .catch(err=>{console.warn("BIIEH language pack could not load:",err);});
window.BIIEHSiteUI={
 applyLanguage:function(code){applyLanguage(code,true)},
 setTheme:function(theme){setTheme(theme,true)},
 getLanguage:function(){return activeLanguage}
};
})();