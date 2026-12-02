// Wishes & Regrets · Practice — second lesson on the same grammar and vocabulary (B1–B2, 90 minutes).
// Gap syntax:  [[answer|alternative]]  typed gap
//              {{right* / wrong / wrong}}  drop-down; the starred option is correct (shuffled unless fixed:true)
// mc items:    the first option is correct; "keep" fixes the display order
// photo cards: img = file name in img/ (jpg). Until the photo is there, the card shows the scene text.

const OK_WORDS = ["correct","ok","✓","✔","+","no mistake","right","c"];

const LESSON = {
  title: "Wishes & Regrets · Practice",
  level: "B1–B2",
  minutes: 90,
  aims: [
    "Повторить I wish / If only + Past Simple, could, Past Perfect, would",
    "Описывать ситуации на фото и формулировать желания и сожаления",
    "Новые форматы: поиск ошибки, конструктор фраз, игра «Память», викторина на время",
    "Отработать 15 выражений урока «Regrets, dreams and second chances»",
    "Читать и обсуждать статью «Five things people regret most»"
  ]
};

const HERO_LINES = [
  ["I wish I ", "'d brought", " an umbrella."],
  ["If only I ", "hadn't dropped", " my phone!"],
  ["I wish this traffic ", "would move", "."],
  ["I wish I ", "could dance", "."],
  ["With ", "hindsight", ", I'd have stayed."]
];

const SECTIONS = [
/* 1 */
{ id:"warm-up", stage:"Warm-up", min:5, mode:"Pairs", title:"Now, past or change?",
  aim:"Быстро вспомнить три значения wish без объяснений учителя.",
  blocks:[
    {type:"ex", id:"w1", kind:"mc", title:"Sort the wishes", instr:"Is each wish about NOW, the PAST, or a CHANGE we want from someone or something?",
     items:[
      {q:"I wish I had a bigger flat.", o:["Now","Past","Change"], keep:["Now","Past","Change"]},
      {q:"If only I hadn't sold my guitar.", o:["Past","Now","Change"], keep:["Now","Past","Change"]},
      {q:"I wish my sister would stop borrowing my clothes.", o:["Change","Now","Past"], keep:["Now","Past","Change"]},
      {q:"I wish I could speak Italian.", o:["Now","Past","Change"], keep:["Now","Past","Change"]},
      {q:"I wish we had taken more photos on holiday.", o:["Past","Now","Change"], keep:["Now","Past","Change"]},
      {q:"I wish the bus would come!", o:["Change","Now","Past"], keep:["Now","Past","Change"]},
      {q:"If only I weren't so tired.", o:["Now","Past","Change"], keep:["Now","Past","Change"]},
      {q:"I wish I hadn't eaten the last biscuit.", o:["Past","Now","Change"], keep:["Now","Past","Change"]}]},
    {type:"teacher", text:"Темп высокий: 2 минуты на всё, затем проверка. Попросите учеников назвать «сигнал»: had / hadn't + V3 / could / would."}
  ]},

/* 2 */
{ id:"photos", stage:"Photo stories", min:15, mode:"Individual → pairs", title:"What do they wish?",
  aim:"Связать грамматику с реальными ситуациями: описать фото и сформулировать желание героя.",
  blocks:[
    {type:"photos", id:"ph", title:"Photo stories", instr:"Look at each photo. What is the person thinking? Complete the wish.",
     items:[
      {img:"rain", scene:"A man is standing in heavy rain. He is wet through and has no umbrella.", text:"“I wish I [[had brought|'d brought|had taken|'d taken]] an umbrella.”"},
      {img:"train", scene:"A woman is running onto the platform, but the train is leaving without her.", text:"“If only I [[had left|'d left]] home five minutes earlier!”"},
      {img:"neighbours", scene:"A man is lying in bed at 2 a.m. with a pillow over his ears. Loud music comes through the wall.", text:"“I wish my neighbours [[would turn]] the music down.”"},
      {img:"office", scene:"A tired woman is working in an empty office late at night.", text:"“I wish I [[didn't have to]] work so late.”"},
      {img:"dance", scene:"A man is sitting at a wedding, watching everyone else dance.", text:"“I wish I [[could dance]] like them.”"},
      {img:"pizza", scene:"Smoke is coming out of the oven. The pizza inside is black.", text:"“I wish I [[hadn't left|had not left]] the pizza in the oven for so long.”"},
      {img:"traffic", scene:"A driver is stuck in a long traffic jam. Nothing is moving.", text:"“I wish this traffic [[would move|would start moving]]!”"},
      {img:"phone", scene:"A girl is holding a phone with a badly cracked screen.", text:"“If only I [[hadn't dropped]] my phone!”"}]},
    {type:"prompts", title:"Then talk in pairs", items:[
      "Choose two photos. What happened before the photo was taken? What happens next?",
      "Has anything like this happened to you? What did you wish at that moment?",
      "Make one more wish for each person: one about now and one about the past."]},
    {type:"teacher", text:"Если фото ещё не загружены, карточки показывают описание сцены: ученики читают его вслух и представляют ситуацию. Задание работает и так."}
  ]},

/* 3 */
{ id:"recap", stage:"Grammar recap", min:5, mode:"Whole class", title:"One step back in time",
  aim:"Коротко напомнить форму. Главная идея: после wish глагол делает «шаг назад».",
  blocks:[
    {type:"steps", rows:[
      ["Reality now","I don't have a car.","I wish I <b>had</b> a car."],
      ["Ability now","I can't swim.","I wish I <b>could</b> swim."],
      ["Reality in the past","I didn't study.","I wish I <b>had studied</b>."],
      ["Annoying now","You never listen!","I wish you <b>would</b> listen."]]},
    {type:"mistakes", items:[
      ["I wish I <s>would be</s> taller.","I wish I <b>were</b> taller."],
      ["I wish I <s>can</s> drive.","I wish I <b>could</b> drive."],
      ["If only I <s>didn't say</s> that yesterday.","If only I <b>hadn't said</b> that yesterday."],
      ["I wish it <s>will</s> stop raining.","I wish it <b>would</b> stop raining."]]}
  ]},

/* 4 */
{ id:"games", stage:"Grammar games", min:20, mode:"Individual → pairs", title:"Hunt, build, transform",
  aim:"Отработать форму в игровых форматах: найти ошибку, собрать фразу, перефразировать.",
  blocks:[
    {type:"hunt", id:"g1", title:"1 · Error hunt", instr:"Each sentence has ONE wrong word. Tap it. Your first tap counts!",
     items:[
      {s:"I wish I *have* more free time.", fix:"had"},
      {s:"If only I *knew* about the exam yesterday!", fix:"had known"},
      {s:"I wish I *would* be taller.", fix:"were (I wish I were taller)"},
      {s:"She wishes she *can* speak Chinese.", fix:"could"},
      {s:"I wish you *will* stop talking in the cinema.", fix:"would"},
      {s:"If only we *didn't* miss the bus this morning.", fix:"hadn't"},
      {s:"I wish it *isn't* so cold today.", fix:"wasn't / weren't"},
      {s:"I wish I *haven't* eaten that cake.", fix:"hadn't"}]},
    {type:"ex", id:"g2", kind:"builder", title:"2 · Sentence builder", instr:"Tap the words in the right order. One word in each set is extra.",
     items:[
      {w:"I · wish · I · had · more · time · have", a:["I wish I had more time"]},
      {w:"If · only · I · hadn't · said · that · didn't", a:["If only I hadn't said that"]},
      {w:"I · wish · you · would · listen · to · me · will", a:["I wish you would listen to me"]},
      {w:"She · wishes · she · could · play · the · piano · can", a:["She wishes she could play the piano"]},
      {w:"I · wish · I · had · taken · that · job · took", a:["I wish I had taken that job"]},
      {w:"If · only · it · would · stop · snowing · will", a:["If only it would stop snowing"]}]},
    {type:"ex", id:"g3", kind:"gap", title:"3 · Complete the conversation", instr:"Two friends are talking after a holiday. Put the verbs in the correct form.",
     items:[
      "<b>Lucy:</b> How was the trip? <b>Sam:</b> Awful. I wish we [[had stayed|'d stayed]] (stay) at home!",
      "<b>Lucy:</b> Why? <b>Sam:</b> It rained every day. I wish the weather [[had been|'d been]] (be) better.",
      "<b>Sam:</b> And the hotel was terrible. If only we [[had read|'d read]] (read) the reviews first.",
      "<b>Sam:</b> Also, my brother complained all the time. I wish he [[would stop]] (stop) complaining about everything!",
      "<b>Lucy:</b> Poor you. <b>Sam:</b> Now I'm back at work. I wish I [[were|was]] (be) still on holiday, even a bad one!",
      "<b>Sam:</b> And I wish I [[could take]] (can / take) another week off, but my boss says no."]},
    {type:"ex", id:"g4", kind:"transform", title:"4 · Key word transformations", instr:"Complete the second sentence so that it means the same as the first. Use the word in capitals.",
     items:[
      {q:"It's a pity I didn't go to the party.", key:"WISH", stem:"I [[wish I had gone|wish I'd gone]] to the party."},
      {q:"I'm sorry I can't help you.", key:"COULD", stem:"I wish [[I could help]] you."},
      {q:"Why don't you ever call me?", key:"WOULD", stem:"I wish [[you would call|you'd call]] me more often."},
      {q:"It's a shame I don't know her number.", key:"ONLY", stem:"If [[only I knew]] her number!"},
      {q:"I regret buying this car.", key:"HADN'T", stem:"I wish [[I hadn't bought]] this car."},
      {q:"Not taking the job was a mistake. I see that now.", key:"HINDSIGHT", stem:"With [[hindsight, I should have taken|hindsight I should have taken]] the job."}]}
  ]},

/* 5 */
{ id:"vocabulary", stage:"Vocabulary", min:15, mode:"Pairs", title:"Regrets, dreams and second chances",
  aim:"Повторить 15 выражений прошлого урока в новых форматах.",
  blocks:[
    {type:"memory", title:"Memory game", instr:"Find the pairs: an expression and its meaning. Fewer moves = better!",
     pairs:[
      ["with hindsight","knowing now what you didn't know then"],
      ["kick yourself","be angry with yourself"],
      ["take for granted","not value something you always have"],
      ["make the most of","use a chance as well as you can"],
      ["a missed opportunity","a chance you didn't take"],
      ["wishful thinking","hoping for something unlikely"],
      ["a dream come true","something you really wanted that happened"],
      ["on the spur of the moment","suddenly, without planning"]]},
    {type:"ex", id:"v1", kind:"gap", title:"1 · One missing word", instr:"Write ONE word to complete each expression.",
     items:[
      "With [[hindsight]], I'd have chosen a different university.",
      "I could [[kick]] myself for forgetting my passport!",
      "Don't take your health for [[granted]].",
      "Let's make the [[most]] of the sunny weather.",
      "Skydiving is number one on my bucket [[list]].",
      "The hotel didn't live [[up]] to our expectations.",
      "We went to Paris on the [[spur]] of the moment.",
      "Getting this job was a dream come [[true]]."]},
    {type:"ex", id:"v2", kind:"mc", title:"2 · What would you say?", instr:"Read the situation. Choose the best expression.",
     items:[
      {q:"“I never thank my mum for cooking. I just expect it.”", o:["I take her for granted.","I have no regrets.","It's a dream come true."]},
      {q:"“I didn't apply for the scholarship, and now it's too late.”", o:["It was a missed opportunity.","It's wishful thinking.","It's on my bucket list."]},
      {q:"“I'm sure I'll win the lottery next week.”", o:["That's wishful thinking.","That's with hindsight.","That's a second chance."]},
      {q:"“I failed my driving test, but I can take it again next month.”", o:["I'll get a second chance.","It was a missed opportunity.","I did it on the spur of the moment."]},
      {q:"“I've done everything I wanted to do in life.”", o:["I have no regrets.","I could kick myself.","It's a pity."]},
      {q:"“When I think about my childhood, I remember summers at my grandma's.”", o:["I look back on those summers.","I live up to those summers.","I take those summers for granted."]}]}
  ]},

/* 6 */
{ id:"reading", stage:"Reading", min:15, mode:"Individual → groups", title:"Five things people regret most",
  aim:"Чтение B2 по теме урока: общее и детальное понимание, лексика в контексте.",
  blocks:[
    {type:"article", img:"reading", scene:"An old woman is looking out of a window, holding a cup of tea.", html:`
<p class="lede">An Australian nurse spent eight years caring for people in the last weeks of their lives. When she asked them what they would do differently, the same five answers came up again and again.</p>
<h4>1 · “I wish I'd had the courage to live my own life.”</h4>
<p>Many people realised too late that they had spent their lives trying to live up to other people's expectations instead of following their own dreams.</p>
<h4>2 · “I wish I hadn't worked so hard.”</h4>
<p>Almost every man she cared for said this. They had missed their children growing up and had taken their partners for granted.</p>
<h4>3 · “I wish I'd said how I felt.”</h4>
<p>Many people had kept quiet to avoid arguments. With hindsight, they felt that hiding their feelings had made them bitter and unhappy.</p>
<h4>4 · “I wish I had stayed in touch with my friends.”</h4>
<p>Busy lives had pulled old friends apart. Only at the very end did people understand what a missed opportunity this was.</p>
<h4>5 · “I wish I had let myself be happier.”</h4>
<p>Many didn't realise that happiness is partly a choice. They had stayed in old habits because change felt frightening.</p>
<p class="lede">The nurse says the lesson is simple: make the most of the time you have. It is never too late to change, until it is.</p>
<p class="src">Adapted from the observations of palliative-care nurse Bronnie Ware.</p>`},
    {type:"ex", id:"r1", kind:"choice", fixed:true, title:"1 · Which regret?", instr:"Which regret (1–5) does each sentence describe?",
     items:[
      "Someone who lost contact with school friends → {{1/2/3/4*/5}}",
      "Someone who studied law only because their father wanted it → {{1*/2/3/4/5}}",
      "Someone who never told their brother they were sorry → {{1/2/3*/4/5}}",
      "Someone who was always at the office and never at school concerts → {{1/2*/3/4/5}}",
      "Someone who was too afraid to try anything new → {{1/2/3/4/5*}}"]},
    {type:"ex", id:"r2", kind:"mc", title:"2 · True, false or not given?", instr:"Choose True, False or Not given.",
     items:[
      {q:"The nurse worked with people at the end of their lives.", o:["True","False","Not given"], keep:["True","False","Not given"]},
      {q:"Most women said they had worked too hard.", o:["Not given","True","False"], keep:["True","False","Not given"]},
      {q:"People who hid their feelings felt better later.", o:["False","True","Not given"], keep:["True","False","Not given"]},
      {q:"The nurse's patients were all from Australia.", o:["Not given","True","False"], keep:["True","False","Not given"]},
      {q:"Some people didn't change because they were afraid.", o:["True","False","Not given"], keep:["True","False","Not given"]}]},
    {type:"ex", id:"r3", kind:"gap", title:"3 · Find it in the text", instr:"Find the expressions in the article that mean the same.",
     items:[
      "be as good as people hoped → [[live up to|live up to expectations]]",
      "not value someone because they are always there → [[take for granted|taken for granted|take someone for granted]]",
      "knowing now what you didn't know then → [[with hindsight|hindsight]]",
      "a chance that was lost → [[a missed opportunity|missed opportunity]]",
      "use something as well as you can → [[make the most of|make the most]]"]},
    {type:"prompts", title:"Discuss in groups", items:[
      "Which of the five regrets do you think is the most common in your country? Why?",
      "Write the five regrets as advice: “Don't work too hard…”, “Tell people…”.",
      "What do you think young people today will wish they had done differently?"]}
  ]},

/* 7 */
{ id:"speaking", stage:"Speaking", min:10, mode:"Pairs / groups", title:"Which would you regret more?",
  aim:"Свободная речь: аргументировать выбор с I wish / If only и лексикой урока.",
  blocks:[
    {type:"dilemmas", items:[
      ["never travelling abroad","never having a pet"],
      ["saying something unkind to a friend","never telling someone you love them"],
      ["a well-paid boring job","a badly-paid exciting job"],
      ["never learning to swim","never learning to drive"],
      ["spending all your savings on a trip","never taking the trip"],
      ["moving abroad and feeling lonely","staying at home and always wondering"]]},
    {type:"compare", photos:[{img:"lookback",scene:"An old man is sitting on a sofa, looking through an old photo album.",cap:"A · Looking back"},{img:"travel",scene:"A young woman with a big backpack is standing in an airport, smiling at the departures board.",cap:"B · Making the most of it"}],
     prompts:["Compare the photos. What might each person be thinking?","What do you think the man wishes he had done? What does the woman want to avoid regretting?","Which person are you more like right now?"]},
    {type:"prompts", title:"Game: two truths and a lie", items:[
      "Write three wishes about yourself: one about now, one about the past and one using would. Two are true, one is false.",
      "Read them to your group. They ask questions and guess which one is the lie.",
      "Example: “I wish I could play the drums. I wish I hadn't cut my hair last month. I wish my brother would tidy his room.”"]}
  ]},

/* 8 */
{ id:"quiz", stage:"Final quiz", min:5, mode:"Individual or teams", title:"Beat the clock",
  aim:"Итоговая проверка в формате игры: 10 вопросов, 20 секунд на каждый, бонус за скорость.",
  blocks:[
    {type:"quiz", items:[
      {q:"I can't drive. I wish I ___ drive.", o:["could","can","would"]},
      {q:"I'm so cold. I wish I ___ a warmer coat.", o:["had","have","would have"]},
      {q:"I failed the test. I wish I ___ harder.", o:["had studied","studied","would study"]},
      {q:"Your friend is always late. You say: “I wish you ___ on time.”", o:["would be","are","will be"]},
      {q:"Which sentence is correct?", o:["I wish I were taller.","I wish I would be taller.","I wish I am taller."]},
      {q:"“If only I ___ that email!” (but I sent it)", o:["hadn't sent","didn't send","wouldn't send"]},
      {q:"With ___, I should have said yes.", o:["hindsight","regret","granted"]},
      {q:"Seeing the pyramids is on my bucket ___.", o:["list","dream","wish"]},
      {q:"Don't ___ your friends for granted.", o:["take","make","give"]},
      {q:"I could ___ myself for losing my keys again!", o:["kick","hit","make"]}]},
    {type:"summary"}
  ]}
];

const VOCAB = [];
