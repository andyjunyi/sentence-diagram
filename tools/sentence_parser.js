/* 英文句子 → 五大句型成分（規則式的簡易判斷，結果一定要讓使用者在畫面上檢查、修改）
   輸出格式和 index.html 的測驗資料一樣：{slot, subject, verb, io?, obj?, comp?}（每個成分是文字，不是 np 物件） */
(function(root){
const ART = new Set(['a','an','the']);
const POSS = new Set(['my','your','his','her','our','their','its']);
const DET = new Set(['this','that','these','those','some','many','two','three','four','five','six','seven','eight','nine','ten','all','every','no','any','each','another','both','several','few','much','one']);
const ADV = new Set(['very','quite','really','always','often','never','sometimes','suddenly','soon','too','finally','also','just','still','usually','even','only','already','again','so','rather','extremely','almost','not','carefully','quickly','slowly','quietly','happily','well']);
const LY_ADJ = new Set(['friendly','lovely','lonely','silly','ugly','lively','elderly','early','holy','costly','deadly','curly','jelly','belly','family','july','ally','bully','rally']);
const PREP = new Set(['in','on','at','to','with','of','for','from','by','about','under','over','into','after','before','near','behind','between','through','around','across','during','without','inside','outside','up','down','off','toward','towards','than','like_prep']);
const PRON_OBJ = new Set(['me','us','him','her','them','you','it']);
const AUX = new Set(['will','can','could','would','shall','should','may','might','must','do','does','did',"don't","doesn't","didn't","won't","can't"]);
const BE = new Set(['am','is','are','was','were','be','been','being']);
const HAVE = new Set(['have','has','had']);

const IRR = {be:['was','been'],begin:['began','begun'],bring:['brought','brought'],buy:['bought','bought'],build:['built','built'],catch:['caught','caught'],choose:['chose','chosen'],come:['came','come'],do:['did','done'],draw:['drew','drawn'],drink:['drank','drunk'],drive:['drove','driven'],eat:['ate','eaten'],fall:['fell','fallen'],feed:['fed','fed'],feel:['felt','felt'],find:['found','found'],fly:['flew','flown'],get:['got','gotten'],give:['gave','given'],go:['went','gone'],grow:['grew','grown'],have:['had','had'],hear:['heard','heard'],hold:['held','held'],keep:['kept','kept'],know:['knew','known'],lead:['led','led'],leave:['left','left'],lend:['lent','lent'],make:['made','made'],meet:['met','met'],pay:['paid','paid'],put:['put','put'],read:['read','read'],ride:['rode','ridden'],ring:['rang','rung'],run:['ran','run'],say:['said','said'],see:['saw','seen'],sell:['sold','sold'],send:['sent','sent'],shine:['shone','shone'],show:['showed','shown'],sing:['sang','sung'],sit:['sat','sat'],sleep:['slept','slept'],speak:['spoke','spoken'],spend:['spent','spent'],stand:['stood','stood'],swim:['swam','swum'],take:['took','taken'],teach:['taught','taught'],tell:['told','told'],think:['thought','thought'],throw:['threw','thrown'],wake:['woke','woken'],wear:['wore','worn'],win:['won','won'],write:['wrote','written'],become:['became','become'],hit:['hit','hit'],cut:['cut','cut'],hurt:['hurt','hurt'],let:['let','let']};
const DBL = new Set(['run','stop','swim','plan','sit','get','put','cut','begin','win','hit','drop','shop','chat','nod','hug','jog','clap','skip','rob','tap','beg','spin','stir']);

/* 動詞分類 */
const LINK  = 'look feel sound taste smell seem become get grow turn stay remain appear'.split(' ');
const DITR  = 'give tell send show buy bring lend teach offer pass pay sell write hand'.split(' ');
const OC_ADJ = 'make keep find paint leave drive consider'.split(' ');
const OC_NP  = 'call name elect appoint crown choose vote'.split(' ');
const GEN = ('eat read like love play sleep swim run walk jump laugh cry smile sing dance rest wait stop ring bark fly howl shout arrive study work live help need want have see hear know open close carry cook plant kick draw paint ' +
  'win lose drink watch visit clean wash fix use take catch throw climb ride drive build move turn start finish learn ask answer enjoy hate buy sell write clap shine fall rise sit stand come go speak talk call push pull cut hold feed ' +
  'rain snow wake think meet wear shout whisper cheer celebrate practice repeat borrow collect decorate protect follow bake sweep wipe pick save share thank invite join hug kiss bite chase hunt jog stir').split(' ');

const FORM2LEMMA = {};
function addForm(f, lemma){ if(!(f in FORM2LEMMA)) FORM2LEMMA[f] = lemma; }
function sForm(b){ return /(s|x|z|ch|sh|o)$/.test(b) ? b+'es' : /[^aeiou]y$/.test(b) ? b.slice(0,-1)+'ies' : b+'s'; }
function ingForm(b){ if(DBL.has(b)) return b+b.slice(-1)+'ing'; if(/ie$/.test(b)) return b.slice(0,-2)+'ying'; if(/[^e]e$/.test(b)) return b.slice(0,-1)+'ing'; return b+'ing'; }
function edForm(b){ if(/e$/.test(b)) return b+'d'; if(/[^aeiou]y$/.test(b)) return b.slice(0,-1)+'ied'; if(DBL.has(b)) return b+b.slice(-1)+'ed'; return b+'ed'; }
new Set([...LINK, ...DITR, ...OC_ADJ, ...OC_NP, ...GEN, ...Object.keys(IRR)]).forEach(b=>{
  addForm(b,b); addForm(sForm(b),b); addForm(ingForm(b),b);
  if(IRR[b]){ addForm(IRR[b][0],b); addForm(IRR[b][1],b); } else addForm(edForm(b),b);
});
addForm('is','be'); addForm('am','be'); addForm('are','be'); addForm('were','be'); addForm('was','be'); addForm('been','be'); addForm('being','be');
['has','had','having'].forEach(f=>addForm(f,'have'));
['does','did','doing','done'].forEach(f=>addForm(f,'do'));

const lc = w=>w.toLowerCase();
const isAdv = w=>{ const l = lc(w); return ADV.has(l) || (/ly$/.test(l) && l.length>4 && !LY_ADJ.has(l)); };
const isDetLike = w=>{ const l = lc(w); return ART.has(l)||POSS.has(l)||DET.has(l); };
const ADJ_RE = /^(happy|sad|angry|tired|boring|bored|sleepy|clean|dirty|green|red|blue|yellow|black|white|brown|pink|hungry|thirsty|good|bad|nice|great|cold|hot|warm|cool|sweet|sour|safe|quiet|loud|noisy|busy|free|ready|sick|rich|poor|proud|shy|brave|kind|strange|funny|afraid|nervous|excited|surprised|comfortable|dry|wet|open|full|empty|awake|asleep|alone|ill|fine|fresh|lazy|crazy|calm|late|easy|hard|difficult|interesting|wrong|right|true|new|old|young|big|small|little|long|short|tall|high|low|bright|dark|soft|smooth|clear|neat|tidy|healthy|upset|puzzled|confused|amazed|worried|scared|pleased|glad|sorry|curious|sure|unhappy|cheerful|gentle|sleepy|lonely|friendly)$/;
const isAdj = w=>{ const l = lc(w); return ADJ_RE.test(l) || /(ful|ous|able|ible|ive|ish|less|ic|ical)$/.test(l) || (/(ing|ed)$/.test(l) && l.length>5 && FORM2LEMMA[l] !== undefined); };
const isVerbForm = w=>lc(w) in FORM2LEMMA;
const cap = s=>s.charAt(0).toUpperCase()+s.slice(1);

/* 一個詞塊的文字 → {head, mods:[{w,t}]}（和 gen_more_quiz.py 的 np() 同樣規則；forceAdv 用在動詞前的修飾語） */
function np(text, forceAdv){
  const words = text.trim().split(/\s+/).filter(Boolean);
  const mods = words.slice(0,-1).map(w=>{
    const l = lc(w);
    const t = forceAdv ? 'adv' : ART.has(l) ? 'art' : POSS.has(l) ? 'poss' : DET.has(l) ? 'det' : ADV.has(l) || isAdv(w) ? 'adv' : 'adj';
    return {w, t};
  });
  return {head: words[words.length-1] || '', mods};
}

function splitSentences(text){
  // 一行一句；一行裡有多句時再以 . ! ? 切開；「英文 | 中文」或 Tab 分隔；英文行下一行若是中文，當作翻譯
  const rows = [];
  const CJK = /[㐀-鿿]/;
  text.split(/\r?\n/).forEach(raw=>{
    let line = raw.trim().replace(/^\s*(\d+[.)、]|[-*•])\s+/, '');
    if(!line) return;
    if(CJK.test(line) && !/[A-Za-z]{2,}/.test(line)){          // 純中文行 → 前一句的翻譯
      const prev = rows[rows.length-1]; if(prev && !prev.zh){ prev.zh = line; return; }
    }
    let zh = '';
    const m = line.match(/^(.*?)\s*(?:\||\t)\s*(.+)$/);
    if(m){ line = m[1].trim(); zh = m[2].trim(); }
    else { const k = line.search(CJK); if(k>0 && /[A-Za-z]/.test(line.slice(0,k))){ zh = line.slice(k).trim(); line = line.slice(0,k).trim(); } }
    const parts = line.split(/(?<=[.!?])\s+(?=[A-Z"'])/).map(s=>s.trim()).filter(Boolean);
    parts.forEach((s,i)=>rows.push({en:s, zh: parts.length===1 ? zh : ''}));
  });
  return rows;
}

/* 主要函式：回傳 {slot, parts:{subject,verb,io,obj,comp}, warns:[]} */
function analyze(en){
  const warns = [];
  const clean = en.replace(/[“”"]/g,'').replace(/\s+/g,' ').trim().replace(/[.!?]+$/,'');
  if(/[,;:]/.test(clean)) warns.push('句子含逗號／分號，測驗只支援單一子句，請檢查或改寫。');
  const tk = clean.replace(/[,;:]/g,'').split(' ').filter(Boolean);
  const out = {slot:'none', parts:{subject:'', verb:'', io:'', obj:'', comp:''}, warns};
  if(tk.length < 2){ warns.push('字數太少，無法判斷。'); out.parts.subject = clean; return out; }
  if(tk.slice(1).some(w=>PREP.has(lc(w)))) warns.push('含介系詞片語（in / on / to…），五大句型測驗不支援，建議改寫。');

  // 1. 找動詞（第一個動詞形態的字；冠詞／所有格後面的字不算）
  let vi = -1;
  for(let i=1;i<tk.length;i++){
    const l = lc(tk[i]); if(!(isVerbForm(l) || AUX.has(l))) continue;
    if(isDetLike(tk[i-1])) continue;
    vi = i; break;
  }
  if(vi < 0){ warns.push('找不到動詞，請手動輸入各成分。'); out.parts.subject = tk[0]; out.parts.verb = tk.slice(1).join(' '); return out; }
  // 動詞前面緊接的副詞，算在動詞的修飾語
  let sEnd = vi; while(sEnd>1 && isAdv(tk[sEnd-1])) sEnd--;
  const verbWords = tk.slice(sEnd, vi+1);
  let head = vi, l0 = lc(tk[vi]);
  // 助動詞／進行式／完成式：把後面的主要動詞也併進來
  const nextMain = ()=>{ let j = vi+1; while(j<tk.length && isAdv(tk[j])) j++; return j<tk.length && isVerbForm(tk[j]) ? j : -1; };
  if(AUX.has(l0) || (BE.has(l0) && nextMain()>0 && /ing$/.test(lc(tk[nextMain()]))) || (HAVE.has(l0) && nextMain()>0)){
    const j = nextMain();
    if(j>0){ verbWords.push(...tk.slice(vi+1, j+1)); head = j; }
  }
  const lemma = FORM2LEMMA[lc(tk[head])] || lc(tk[head]);
  const subject = tk.slice(0, sEnd).join(' ');
  let rest = tk.slice(head+1);
  out.parts.subject = subject;

  // 2. 句尾的副詞：搬到動詞前面（五大句型的圖解不放句尾副詞）
  const tailAdv = [];
  while(rest.length && isAdv(rest[rest.length-1]) && !(rest.length===1 && BE.has(lemma))){ tailAdv.unshift(rest.pop()); }
  if(tailAdv.length){ verbWords.splice(verbWords.length-1, 0, ...tailAdv); warns.push(`副詞「${tailAdv.join(' ')}」已移到動詞前面（${verbWords.join(' ')}）。`); }
  out.parts.verb = verbWords.join(' ');

  // 3. 動詞後面的成分
  if(!rest.length){ out.slot = 'none'; return out; }
  const startsNP = (i)=>i>0 && (isDetLike(rest[i]));
  const rs = rest.join(' ');
  if(lemma==='be' || LINK.includes(lemma)){ out.slot='sc'; out.parts.comp = rs; return out; }

  if(DITR.includes(lemma)){
    let k = -1;
    if(PRON_OBJ.has(lc(rest[0])) && rest.length>=2) k = 1;
    else if(/^[A-Z]/.test(rest[0]) && rest.length>=2 && !isDetLike(rest[0])) k = 1;
    else { for(let i=1;i<rest.length;i++) if(startsNP(i)){ k = i; break; } }
    if(k<0 && rest.length>=3){ k = 1; warns.push('不確定直接受詞從哪裡開始，請檢查。'); }
    if(k>0){ out.slot='io+do'; out.parts.io = rest.slice(0,k).join(' '); out.parts.obj = rest.slice(k).join(' '); return out; }
  }
  if(OC_NP.includes(lemma) && rest.length>=2){
    let k = -1; for(let i=rest.length-1;i>0;i--) if(startsNP(i)){ k = i; break; }
    if(k<0) k = rest.length-1;
    out.slot='oc'; out.parts.obj = rest.slice(0,k).join(' '); out.parts.comp = rest.slice(k).join(' '); return out;
  }
  if((OC_ADJ.includes(lemma) || OC_NP.includes(lemma)) && rest.length>=2 && isAdj(rest[rest.length-1])){
    let k = rest.length-1; while(k>1 && isAdv(rest[k-1])) k--;
    out.slot='oc'; out.parts.obj = rest.slice(0,k).join(' '); out.parts.comp = rest.slice(k).join(' '); return out;
  }
  out.slot='do'; out.parts.obj = rs; return out;
}

const api = {np, splitSentences, analyze, cap};
if(typeof module !== 'undefined') module.exports = api; else root.SentenceParser = api;
})(typeof window !== 'undefined' ? window : globalThis);
