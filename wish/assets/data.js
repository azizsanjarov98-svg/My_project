// I wish / If only — lesson content (B1–B2, 90 minutes).
// Gap syntax:  [[answer|alternative]]  typed gap
//              {{right* / wrong / wrong}}  drop-down; the starred option is correct (shuffled unless fixed:true)
// mc items:    the first option is correct (shown shuffled)

const OK_WORDS = ["correct","ok","✓","✔","+","no mistake","right","c"];

const LESSON = {
  title: "Wishes & Regrets",
  level: "B1–B2",
  minutes: 90,
  aims: [
    "Говорить о нереальном настоящем: I wish / If only + Past Simple, could",
    "Выражать сожаление о прошлом: I wish / If only + Past Perfect",
    "Жаловаться и просить перемен: I wish + would",
    "Различать hope и wish; B2: I'd rather / It's time + Past",
    "Лексика по теме «Сожаления и мечты» (15 выражений)"
  ]
};

/* hero typewriter lines: [before, highlighted verb form, after] */
const HERO_LINES = [
  ["I wish I ", "had", " more time."],
  ["If only I ", "had known", "."],
  ["I wish you ", "would listen", " to me."],
  ["I wish I ", "could fly", "."],
  ["If only it ", "weren't", " Monday."]
];

const SECTIONS = [
/* ---------------------------------------------------------------- 1 */
{ id:"lead-in", stage:"Lead-in", min:5, mode:"Pairs", title:"If you had three wishes…",
  aim:"Разогреть тему, вызвать интерес, услышать, что ученики уже умеют.",
  blocks:[
    {type:"cards3", items:[
      {q:"“I wish I were taller.”", n:"Talking about now"},
      {q:"“If only I hadn't sent that message!”", n:"Talking about the past"},
      {q:"“I wish it would stop raining.”", n:"Wanting a change"}]},
    {type:"prompts", title:"Discuss in pairs", items:[
      "A genie gives you three wishes. What do you ask for? Why?",
      "What is one thing you would change about your daily routine?",
      "Is there anything you did last year that you would do differently now?",
      "Look at the three quotes above. Which one is about the present, the past and the future?"]},
    {type:"teacher", text:"Не исправляйте ошибки на этом этапе: послушайте, какие формы ученики используют после wish. Запишите 2–3 типичные ошибки на доску, вернитесь к ним после грамматики."}
  ]},

/* ---------------------------------------------------------------- 2 */
{ id:"reading", stage:"Read & notice", min:10, mode:"Individual → pairs", title:"A letter to my younger self",
  aim:"Увидеть конструкции в контексте и самим вывести правило (guided discovery).",
  blocks:[
    {type:"letter", text:`
<p class="salute">Dear 15-year-old me,</p>
<p>I'm writing this from my small flat in Manchester, and there are a few things I really want to tell you.</p>
<p>First of all, stop worrying about your looks. I know <mark data-n="1">you wish you were taller</mark>, but nobody cares, honestly.</p>
<p>Secondly, <mark data-n="2">I wish I had listened to Mum</mark> when she told me to keep practising the piano. I gave up after two years, and now <mark data-n="3">I wish I could play</mark> more than one song. <mark data-n="4">If only I hadn't been so lazy!</mark></p>
<p>Also, <mark data-n="5">I wish I hadn't spent all my savings</mark> on that expensive phone. It broke after six months.</p>
<p>My life is good now, but it isn't perfect. <mark data-n="6">I wish I didn't spend so much time</mark> on social media, and <mark data-n="7">I wish my neighbour would stop playing the drums</mark> at midnight!</p>
<p>My advice? Take risks, say yes to new things, and don't take your friends for granted. You won't regret it.</p>
<p class="salute">Love,<br>Future you</p>`},
    {type:"ex", id:"r1", kind:"mc", title:"True or false?", instr:"Read the letter. Choose True or False.", fixed:true,
     items:[
      {q:"The writer can play the piano well now.", o:["False","True"], keep:["True","False"]},
      {q:"The writer was happy with the expensive phone.", o:["False","True"], keep:["True","False"]},
      {q:"The writer's life is good but not perfect.", o:["True","False"], keep:["True","False"]},
      {q:"The writer is annoyed by a neighbour.", o:["True","False"], keep:["True","False"]}]},
    {type:"ex", id:"r2", kind:"choice", fixed:true, title:"Notice the grammar",
     instr:"Look at the highlighted phrases 1–7. What does each one talk about? Choose A, B, C or D.",
     legend:["A · a situation now that we want to be different","B · an ability we don't have now","C · something in the past we regret","D · somebody's behaviour that annoys us"],
     items:[
      "1 · you wish you were taller → {{A*/B/C/D}}",
      "2 · I wish I had listened to Mum → {{A/B/C*/D}}",
      "3 · I wish I could play → {{A/B*/C/D}}",
      "4 · If only I hadn't been so lazy → {{A/B/C*/D}}",
      "5 · I wish I hadn't spent all my savings → {{A/B/C*/D}}",
      "6 · I wish I didn't spend so much time → {{A*/B/C/D}}",
      "7 · I wish my neighbour would stop → {{A/B/C/D*}}"]},
    {type:"teacher", text:"CCQ после задания: «Is the writer tall?» (No.) «Did the writer listen to Mum?» (No.) «Does the writer want the neighbour to change?» (Yes.) Обратите внимание: глагол после wish стоит «на шаг в прошлом»."}
  ]},

/* ---------------------------------------------------------------- 3 */
{ id:"grammar", stage:"Form & meaning", min:10, mode:"Whole class", title:"How I wish and If only work",
  aim:"Закрепить форму, значение и произношение; проверить понимание через CCQ.",
  blocks:[
    {type:"grammar", items:[
      {tag:"Now", tl:"now", title:"Present: unreal situation", form:"wish / if only + <b>Past Simple</b> (or Past Continuous)",
       ex:["I wish I <b>had</b> a car.","If only I <b>were</b> on holiday!","I wish it <b>wasn't raining</b>."],
       note:"After wish we often use <b>were</b> for all persons: I wish I were… (was is fine in speaking).",
       ccq:[["“I wish I had a car.” Do I have a car?","No."],["Is this about now or the past?","Now."]]},
      {tag:"Now", tl:"ability", title:"Present: ability", form:"wish / if only + <b>could</b> + infinitive",
       ex:["I wish I <b>could</b> swim.","If only we <b>could</b> stay longer."],
       note:"Not: <s>I wish I can swim</s>.",
       ccq:[["“I wish I could swim.” Can I swim?","No."],["Do I want to be able to swim?","Yes."]]},
      {tag:"Past", tl:"past", title:"Past: regret", form:"wish / if only + <b>Past Perfect</b>",
       ex:["I wish I <b>had studied</b> harder.","If only I <b>hadn't said</b> that!"],
       note:"We can't change the past, so this is about regret. Not: <s>I wish I studied harder</s> for a past event.",
       ccq:[["“I wish I had studied harder.” Did I study hard?","No."],["Can I change it now?","No."]]},
      {tag:"Change", tl:"would", title:"Annoyance / wanting a change", form:"wish / if only + somebody + <b>would</b> + infinitive",
       ex:["I wish you <b>would</b> stop talking!","I wish it <b>would</b> stop raining."],
       note:"Not with I/we about ourselves: <s>I wish I would be taller</s> → I wish I were taller.",
       ccq:[["“I wish you would stop talking.” Are you talking now?","Yes."],["Am I happy about it?","No. I want it to change."]]}
    ]},
    {type:"compare", title:"hope or wish?", rows:[
      ["<b>hope</b> + present / will","something possible, we don't know the result","I hope you <b>pass</b> the exam."],
      ["<b>wish</b> + past","something unreal or impossible now","I wish I <b>were</b> rich."],
      ["<b>wish</b> + somebody + noun","formal good wishes","We wish you a happy New Year."]]},
    {type:"compare", title:"B2 extension: same “step back” after these phrases", rows:[
      ["<b>I'd rather</b> + somebody + past","preference about another person","I'd rather you <b>didn't</b> smoke here."],
      ["<b>It's (high) time</b> + past","something should already happen","It's time we <b>left</b>."],
      ["<b>wish</b> + to-infinitive","formal = want","I wish <b>to speak</b> to the manager."]]},
    {type:"pron", title:"Pronunciation: contractions and stress", items:[
      ["I wish I'd known.","/aɪd/: I'd = I had"],
      ["I wish you'd stop.","/juːd/: you'd = you would"],
      ["If ONLY I'd listened!","stress falls on ONLY"],
      ["I wish I were there.","were is weak: /wə/"]]}
  ]},

/* ---------------------------------------------------------------- 4 */
{ id:"practice", stage:"Controlled practice", min:20, mode:"Individual → check in pairs", title:"Practice",
  aim:"Отработать форму в контролируемых упражнениях от простого к сложному.",
  blocks:[
    {type:"teacher", text:"Упражнения идут от простого к сложному. На уроке: 1–4 (≈15 мин) и проверка в парах. Если времени мало, 5 и 6 (B2) дайте на дом. Сильной группе можно сразу начать с 3."},
    {type:"ex", id:"p1", kind:"choice", title:"1 · Choose the correct form", instr:"Choose the correct option.",
     items:[
      "I wish I {{had*/have/would have}} more free time.",
      "If only I {{hadn't eaten*/didn't eat/wouldn't eat}} so much cake last night!",
      "I wish you {{would stop*/will stop/are stopping}} interrupting me!",
      "She wishes she {{could*/can/would}} speak Japanese.",
      "I wish I {{were*/am/will be}} on a beach right now.",
      "We wish we {{had booked*/booked/would book}} the tickets earlier. Now they're sold out.",
      "I wish it {{would*/will/is}} stop raining.",
      "Tom wishes he {{didn't live*/doesn't live/wouldn't live}} so far from work.",
      "If only I {{had known*/knew/would know}} about the party yesterday!",
      "I {{hope*/wish}} you have a great holiday."]},
    {type:"ex", id:"p2", kind:"gap", title:"2 · Put the verb in the correct form", instr:"Write the correct form of the verb in brackets.",
     items:[
      "I'm so tired. I wish I [[had gone|'d gone]] (go) to bed earlier last night.",
      "I wish I [[knew]] (know) the answer to this question.",
      "My sister wishes she [[could drive]] (can / drive).",
      "If only we [[had]] (have) a bigger flat!",
      "I wish my brother [[would tidy]] (tidy) his room. It's a mess!",
      "Mark wishes he [[hadn't said]] (not / say) that to his boss.",
      "I wish I [[were|was]] (be) better at maths.",
      "If only it [[weren't|wasn't]] (not / be) so cold today.",
      "They wish they [[had saved|'d saved]] (save) more money when they were young.",
      "I wish people [[wouldn't drop]] (not / drop) litter in the park."]},
    {type:"ex", id:"p3", kind:"gap", title:"3 · Make a wish", instr:"Read the situation and complete the wish.",
     situ:true,
     items:[
      "<i>I can't swim.</i><br>I wish I [[could swim]].",
      "<i>I don't have a car.</i><br>I wish I [[had]] a car.",
      "<i>I didn't study for the test.</i><br>I wish I [[had studied|'d studied]] for the test.",
      "<i>My neighbour plays loud music every night.</i><br>I wish my neighbour [[wouldn't play|would stop playing]] loud music every night.",
      "<i>I'm not on holiday.</i><br>I wish I [[were|was]] on holiday.",
      "<i>I ate too much.</i><br>I wish I [[hadn't eaten]] so much.",
      "<i>It's raining and I want to go out.</i><br>I wish it [[would stop raining|wasn't raining|weren't raining|would stop]].",
      "<i>I lost my keys.</i><br>If only I [[hadn't lost]] my keys."]},
    {type:"ex", id:"p4", kind:"choice", title:"4 · hope or wish?", instr:"Choose hope or wish.",
     items:[
      "I {{hope*/wish}} you feel better soon.",
      "I {{wish*/hope}} you were here with me.",
      "We {{hope*/wish}} it doesn't rain tomorrow.",
      "She {{wishes*/hopes}} she had more friends.",
      "I {{hope*/wish}} I passed the exam yesterday. I'll find out on Friday.",
      "I {{wish*/hope}} I had passed the exam. Now I have to take it again."]},
    {type:"ex", id:"p5", kind:"error", title:"5 · Find the mistake", instr:"Some sentences have a mistake. Write the correct word(s). If the sentence is correct, write CORRECT.",
     items:[
      {q:"I wish I have more money.", a:["had","I wish I had more money"]},
      {q:"If only I didn't say that yesterday!", a:["hadn't said","had not said","If only I hadn't said that yesterday"]},
      {q:"I wish I would be taller.", a:["were","was","I wish I were taller","I wish I was taller"]},
      {q:"I wish you would stop shouting.", a:OK_WORDS},
      {q:"She wishes she can speak French.", a:["could","could speak","She wishes she could speak French"]},
      {q:"I wish it isn't so hot today.", a:["wasn't","weren't","I wish it wasn't so hot today","I wish it weren't so hot today"]},
      {q:"If only I had listened to my parents.", a:OK_WORDS},
      {q:"I hope you were here.", a:["wish","I wish you were here"]}]},
    {type:"ex", id:"p6", kind:"transform", title:"6 · Key word transformations (B2)", instr:"Complete the second sentence so that it means the same as the first. Use the word in capitals and 2–5 words.",
     items:[
      {q:"I regret not learning to cook.", key:"WISH", stem:"I [[wish I had learnt|wish I had learned|wish I'd learnt|wish I'd learned]] to cook."},
      {q:"It's a pity I can't come to your party.", key:"ONLY", stem:"If [[only I could come|only I could go]] to your party."},
      {q:"Please stop talking during the film!", key:"WOULD", stem:"I wish [[you would stop talking|you'd stop talking|you wouldn't talk]] during the film."},
      {q:"I'm sorry I didn't tell her the truth.", key:"HAD", stem:"I wish [[I had told her|I'd told her]] the truth."},
      {q:"It's a shame I don't live near the sea.", key:"LIVED", stem:"I [[wish I lived]] near the sea."},
      {q:"I'd prefer you not to smoke here.", key:"RATHER", stem:"I'd [[rather you didn't smoke]] here."},
      {q:"We should leave now. It's late.", key:"TIME", stem:"It's [[time we left|high time we left|about time we left]]."}]}
  ]},

/* ---------------------------------------------------------------- 5 */
{ id:"vocabulary", stage:"Vocabulary", min:15, mode:"Individual → pairs", title:"Regrets, dreams and second chances",
  aim:"Ввести 15 выражений по теме и отработать их в контексте.",
  blocks:[
    {type:"flash"},
    {type:"ex", id:"v1", kind:"match", title:"1 · Match the expressions", instr:"Match the expressions (1–8) with the meanings (A–H).",
     pairs:[
      ["with hindsight","understanding a situation only after it has happened"],
      ["kick yourself","be angry with yourself for a stupid mistake"],
      ["take something for granted","not value something because you always have it"],
      ["make the most of","use an opportunity as well as you can"],
      ["live up to expectations","be as good as people hoped"],
      ["on the spur of the moment","suddenly, without planning"],
      ["wishful thinking","believing something because you want it to be true"],
      ["a bucket list","things you want to do before you die"]]},
    {type:"ex", id:"v2", kind:"bank", title:"2 · Looking back", instr:"Complete the text with the expressions from the box. There are two extra expressions.",
     bank:["look back on","on the spur of the moment","live up to","With hindsight","have no regrets","kick myself","a missed opportunity","make the most of","take things for granted","bucket list","wishful thinking","a dream come true"],
     text:"When I [[look back on]] my twenties, I have to admit I made some mistakes. I left university [[on the spur of the moment]] to travel around Asia. My parents were upset, because I didn't [[live up to]] their expectations. [[With hindsight]], I think the trip was the best decision of my life, so I [[have no regrets]] about it. But I do [[kick myself]] for not learning Chinese while I was there. What [[a missed opportunity]]! Now I try to [[make the most of]] every chance I get, and I don't [[take things for granted]] any more. Visiting Japan is still on my [[bucket list]]."},
    {type:"ex", id:"v3", kind:"choice", title:"3 · Choose the right word", instr:"Choose the word that completes the expression.",
     items:[
      "It's such a {{pity*/regret/hindsight}} that you can't stay longer.",
      "Winning the competition was a dream come {{true*/real/right}}.",
      "I could kick {{myself*/me/my}} for missing the bus!",
      "Thinking the exam will be easy is just wishful {{thinking*/hoping/wishing}}.",
      "Make the {{most*/best/more}} of your time at university.",
      "Everybody deserves a second {{chance*/opportunity/try}}."]}
  ]},

/* ---------------------------------------------------------------- 6 */
{ id:"listening", stage:"Listening", min:10, mode:"Individual", title:"Three people, three regrets",
  aim:"Услышать конструкции в живой речи и выделить конкретную информацию.",
  blocks:[
    {type:"listen", speakers:[
      {name:"Anna", lang:"en-GB", pitch:1.15, text:"When I was at university, I had the chance to study in Spain for a year, but I said no, because I didn't want to leave my boyfriend. We broke up six months later! I really wish I'd gone. It was a missed opportunity. With hindsight, I should have been braver."},
      {name:"Mark", lang:"en-GB", pitch:0.85, text:"My problem is my job. I work in an office from nine to six, and I hardly ever see daylight. I wish I worked outside, maybe as a gardener. And I wish my boss would stop sending emails at eleven o'clock at night!"},
      {name:"Leila", lang:"en-US", pitch:1.05, text:"I don't really have big regrets. Of course, I kick myself sometimes, like when I bought a sofa on the spur of the moment and it didn't fit in my flat! If only I'd measured the room first. But generally, I try to make the most of every day."}]},
    {type:"ex", id:"l1", kind:"choice", fixed:true, title:"1 · Who says it?", instr:"Listen and choose the speaker: Anna, Mark or Leila.",
     items:[
      "regrets a decision about studying abroad → {{Anna*/Mark/Leila}}",
      "would like a different job → {{Anna/Mark*/Leila}}",
      "bought something without thinking → {{Anna/Mark/Leila*}}",
      "is annoyed by another person's behaviour → {{Anna/Mark*/Leila}}",
      "doesn't have big regrets → {{Anna/Mark/Leila*}}",
      "thinks they weren't brave enough → {{Anna*/Mark/Leila}}"]},
    {type:"ex", id:"l2", kind:"gap", title:"2 · Complete what they said", instr:"Listen again and complete the sentences.",
     items:[
      "Anna: “I really wish I [['d gone|had gone]].”",
      "Anna: “It was a missed [[opportunity]].”",
      "Mark: “I wish I [[worked]] outside.”",
      "Mark: “I wish my boss [[would stop]] sending emails.”",
      "Leila: “If only I [['d measured|had measured]] the room first.”"]}
  ]},

/* ---------------------------------------------------------------- 7 */
{ id:"speaking", stage:"Speaking", min:15, mode:"Pairs / groups", title:"Regret roulette",
  aim:"Свободная речь: использовать грамматику и лексику урока в разговоре.",
  blocks:[
    {type:"roulette", items:[
      "a skill you wish you had learned as a child",
      "something you wish you hadn't bought",
      "something you wish you could change about your town",
      "something you wish your family or friends would stop doing",
      "a place you wish you could visit right now",
      "a decision you wish you had made differently",
      "something you wish were cheaper",
      "something you wish someone had told you earlier",
      "a habit you wish you didn't have",
      "a famous person you wish you could meet",
      "something you wish schools taught",
      "a day you wish you could live again",
      "something you wish technology could do",
      "something you wish people would stop doing online",
      "a language you wish you spoke",
      "the first thing on your bucket list"]},
    {type:"roles", items:[
      {t:"Flatmates", a:"Your flatmate never washes the dishes and plays music late. Complain politely: “I wish you would…”, “I'd rather you didn't…”.", b:"You think your flatmate is too strict. Explain and make wishes about them too."},
      {t:"The concert", a:"You missed your favourite band's only concert because you overslept. Tell your friend how you feel: “If only I had…”.", b:"Your friend went to the concert. Ask questions and make them feel better."},
      {t:"Parent and teenager", a:"Parent: you think your child spends too much time on the phone. “I wish you would…”, “It's time you…”.", b:"Teenager: you wish your parents trusted you more. “I wish you were…”, “If only you could…”."}]},
    {type:"prompts", title:"Discussion (B2)", items:[
      "Is it worse to regret something you did or something you didn't do? Why?",
      "Do social media make people wish for things they don't need?",
      "What do you wish you had known at 15?",
      "Can regrets be useful? How?",
      "Which is more important: making the most of today or planning for the future?"]}
  ]},

/* ---------------------------------------------------------------- 8 */
{ id:"writing", stage:"Homework", min:15, hw:true, mode:"Writing · at home", title:"Dear younger me…",
  aim:"Домашнее задание: связный текст с разными типами wish. Если на уроке осталось время, начните писать в классе.",
  blocks:[
    {type:"writing", min:120, max:150,
     prompt:"Write a letter to yourself five or ten years ago (120–150 words). Tell your younger self what you wish were different now, what you regret and what advice you would give.",
     checks:[
      ["wish + Past Simple (now)", "\\bwish(es)?\\s+\\w+\\s+(were|was|had|knew|lived|didn't|did|spent|worked|\\w+ed)\\b"],
      ["wish + Past Perfect (regret)", "\\b(wish(es)?|only)\\s+\\w+\\s+(had|'d)\\s+(not\\s+)?\\w+(ed|en|t|wn|ne|ght)\\b|\\b(wish(es)?|only)\\s+\\w+\\s+hadn't\\b"],
      ["wish + would / could", "\\bwish(es)?\\s+\\w+(\\s+\\w+)?\\s+(would|could|wouldn't|couldn't)\\b"],
      ["If only", "\\bif only\\b"]],
     vocab:["regret","look back","hindsight","missed opportunity","kick myself","pity","shame","for granted","make the most","second chance","live up to","no regrets","dream come true","bucket list","spur of the moment","wishful thinking"]}
  ]},

/* ---------------------------------------------------------------- 9 */
{ id:"exit", stage:"Exit ticket", min:5, mode:"Individual", title:"Five-question check",
  aim:"Быстро проверить, что ученики усвоили; увидеть, кому нужна помощь.",
  blocks:[
    {type:"ex", id:"x1", kind:"mc", title:"Exit ticket", instr:"Choose the correct answer.",
     items:[
      {q:"I can't speak French. I wish I ___ French.", o:["could speak","can speak","would speak"]},
      {q:"I said something rude yesterday. I wish I ___ that.", o:["hadn't said","didn't say","wouldn't say"]},
      {q:"Which sentence is wrong?", o:["I wish I would be rich.","I wish I were rich.","I wish I was rich."]},
      {q:"Your friend has an exam tomorrow. You say: “I ___ you pass!”", o:["hope","wish","would wish"]},
      {q:"With ___, I should have taken that job.", o:["hindsight","regret","wishful thinking"]}]},
    {type:"summary"}
  ]}
];

const VOCAB = [
  {w:"regret", ipa:"/rɪˈɡret/", d:"to feel sorry about something you did or didn't do", ru:"сожалеть; сожаление", ex:"I regret not travelling more when I was young."},
  {w:"look back on", ipa:"/lʊk bæk ɒn/", d:"to think about something in your past", ru:"вспоминать, оглядываться назад", ex:"When I look back on my school years, I smile."},
  {w:"with hindsight", ipa:"/ˈhaɪndsaɪt/", d:"understanding a situation only after it has happened", ru:"задним числом, оглядываясь назад", ex:"With hindsight, I should have taken the job."},
  {w:"a missed opportunity", ipa:"/mɪst ˌɒpəˈtjuːnəti/", d:"a chance that you didn't take", ru:"упущенная возможность", ex:"Not learning Spanish in Madrid was a missed opportunity."},
  {w:"kick yourself", ipa:"/kɪk jɔːˈself/", d:"to be angry with yourself for a stupid mistake", ru:"корить себя", ex:"I could kick myself for forgetting her birthday."},
  {w:"it's a pity / a shame", ipa:"/ˈpɪti/ /ʃeɪm/", d:"it's sad or disappointing", ru:"жаль", ex:"It's a pity you can't come to the party."},
  {w:"take something for granted", ipa:"/ˈɡrɑːntɪd/", d:"not to value something because you always have it", ru:"принимать как должное", ex:"Don't take your friends for granted."},
  {w:"make the most of", ipa:"/meɪk ðə məʊst əv/", d:"to use an opportunity as well as you can", ru:"использовать по максимуму", ex:"Make the most of your time at university."},
  {w:"a second chance", ipa:"/ˈsekənd tʃɑːns/", d:"another opportunity to do something", ru:"второй шанс", ex:"Everybody deserves a second chance."},
  {w:"live up to expectations", ipa:"/lɪv ʌp tə/", d:"to be as good as people hoped", ru:"оправдать ожидания", ex:"The film didn't live up to my expectations."},
  {w:"have no regrets", ipa:"/rɪˈɡrets/", d:"not to feel sorry about anything", ru:"ни о чём не жалеть", ex:"I left my job, and I have no regrets."},
  {w:"a dream come true", ipa:"/driːm kʌm truː/", d:"something you wanted very much that has happened", ru:"сбывшаяся мечта", ex:"Meeting my favourite singer was a dream come true."},
  {w:"a bucket list", ipa:"/ˈbʌkɪt lɪst/", d:"a list of things you want to do before you die", ru:"список того, что хочется сделать в жизни", ex:"Seeing the Northern Lights is on my bucket list."},
  {w:"on the spur of the moment", ipa:"/spɜː/", d:"suddenly, without planning", ru:"спонтанно, под влиянием момента", ex:"We booked the trip on the spur of the moment."},
  {w:"wishful thinking", ipa:"/ˈwɪʃfl ˈθɪŋkɪŋ/", d:"believing something will happen because you want it, not because it is likely", ru:"принятие желаемого за действительное", ex:"Passing without studying is just wishful thinking."}
];
