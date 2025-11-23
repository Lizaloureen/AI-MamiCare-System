"""Centralised language support for predefined phrases and EPDS content."""

from __future__ import annotations

from typing import Dict, List

SUPPORTED_LANGUAGES: Dict[str, str] = {
    "en": "English",
    "sw": "Kiswahili",
    "ki": "Gikuyu",
}


def ensure_language_code(language: str | None) -> str:
    if not language:
        return "en"
    language = language.lower()
    return language if language in SUPPORTED_LANGUAGES else "en"


PHRASES: Dict[str, Dict[str, str]] = {
    "welcome_message": {
        "en": "Hello, I'm MamiCare. I'm here to listen and offer gentle support. How are you feeling today?",
        "sw": "Hujambo, mimi ni MamiCare. Niko hapa kukusikiliza na kukupa msaada wa upole. Unajisikiaje leo?",
        "ki": "Wi wihi, nii MamiCare. Ndi haha guthiganiria na guthukuhia wendo. Wirugwo atia uyu muti?",
    },
    "chat_disclaimer": {
        "en": "Disclaimer: I provide supportive information but cannot replace care from a trained professional.",
        "sw": "Tahadhari: Ninatoa taarifa za msaada tu na siwezi kuchukua nafasi ya mtaalamu wa afya aliyehitimu.",
        "ki": "Ukumenyererio: Ndi haha guthiga uthoni no ndingakorwo murutani wa guthoma wendo wa uthoni.",
    },
    "chat_support_intro": {
        "en": "Here are a few gentle ideas you can try today:",
        "sw": "Haya ni mawazo machache ya upole unayoweza kujaribu leo:",
        "ki": "Nĩ ino ciugo cigima iria wenda kũgeria ũyu mũthenya:",
    },
    "chat_support_outro": {
        "en": "Take what feels doable and leave the rest. I'm here whenever you want to check in again.",
        "sw": "Chukua yale yanayokufaa na acha yaliyosalia. Niko hapa kila ukihitaji kuzungumza tena.",
        "ki": "Rĩa igũtukumaga rĩihokie na ũrie ũngĩgũtungatwo rĩngĩ. Ndi haha rĩrĩa wenda gũcooka.",
    },
    "chat_greeting_open": {
        "en": "Hi, I’m MamiCare. I’m glad you reached out today. 💛\nHow are you feeling in your pregnancy or after birth right now?",
    },
    "chat_reflection": {
        "en": "Thanks for sharing: \"{message}\".",
        "sw": "Nasikia ukisema: \"{message}\".",
        "ki": "Ndikuhurira ugetha: \"{message}\".",
    },
    "chat_validation": {
        "en": "I'm really glad you reached out. Let's take a breath and explore this together.",
    },
    "rag_missing": {
        "en": (
            "I want to support you, but I need a knowledge base to provide reliable information. "
            "Please ask the support team to build the RAG index."
        ),
        "sw": (
            "Ningependa kukusaidia, lakini ninahitaji hazina ya maarifa ili nitoe taarifa sahihi. "
            "Tafadhali mjulishe timu ya msaada wajenge kumbukumbu ya RAG."
        ),
        "ki": (
            "Ndihotaga kukuhe wendo, no nginya ngikorwo na mwaki wa uthoni nditige uhoro wakwenda. "
            "Wiiwiyie andu a guthomithia mehe index ya RAG."
        ),
    },
    "rag_intro": {
        "en": "I hear how you are feeling. Based on what you shared, here are gentle tips from trusted maternal health resources:",
        "sw": "Ninakuelewa unavyojisikia. Kutokana na ulichoshiriki, hapa kuna ushauri wa upole kutoka vyanzo vinavyoaminika vya afya ya mama:",
        "ki": "Ndikuhurira wega wimuiguo. Kuuma na wendo wake, ndi mune wendo wa kireheo kuuma cianda ciathini cia andu a mathaari:",
    },
    "rag_positive_intro": {
        "en": "I love hearing that lift in your mood. Here are a few ways to nurture these good moments:",
        "sw": "Nafurahia kusikia hali yako ikipanda. Hapa kuna njia za kutunza hisia hizi nzuri:",
        "ki": "Ni guthagia muno gucoka ukioneka wina thayu. Ndi ciugo iria ingi cia kugutetera wendo uyu mwega:",
    },
    "rag_disclaimer": {
        "en": "Remember, I'm here to support you but I cannot replace a trained professional. If things feel heavier, reach out to a healthcare provider or trusted support line.",
        "sw": "Kumbuka, niko hapa kukusaidia lakini siwezi kuchukua nafasi ya mtaalamu aliyehitimu. Ukihisi mambo yanakuwa mazito, wasiliana na mtaalamu wa afya au huduma ya msaada.",
        "ki": "Wiririe ati, ndi haha guthukuhia no ndingakorwo murutani. Ukaona meci iguaga muno, hitma mthomithia wa uthoni kana muria wa wendo wa kuthii mukurire.",
    },
    "rag_positive_outro": {
        "en": "Keep celebrating your progress and let others know what keeps you feeling grounded.",
        "sw": "Endelea kusherehekea hatua zako na uwajulishe wengine nini kinakufanya uendelee kuwa mtulivu.",
        "ki": "Thii ukigwetera uria uthondekeire na wariria andu a haha indo iria ikuhuthikiria gukuona thayu.",
    },
    "safety_message": {
        "en": (
            "I'm really glad you told me. Your life and safety matter so much. "
            "Please reach out to someone you trust right now, or contact a professional support line."
        ),
        "sw": (
            "Nashukuru sana umeniambia. Maisha yako na usalama wako ni muhimu sana. "
            "Tafadhali zungumza na mtu unayemuamini sasa hivi, au piga simu kwa huduma ya msaada kitaalam."
        ),
        "ki": (
            "Ni gutiria muno uguteria. Moyo wako na kihooto kiaku ni kia mutiria wendo. "
            "Witikirire mundu wa gwikaga gutirira ugiri, kana uhurie muhuti wa wendo wa kuheirwo uthoni."
        ),
    },
    "safety_resources": {
        "en": (
            "Kenya Ministry of Health Mental Health Hotline: 1199. "
            "Befrienders Kenya: +254 722 178 177. "
            "If you feel unsafe, contact emergency services or visit the nearest hospital."
        ),
        "sw": (
            "Nambari ya dharura ya afya ya akili - Wizara ya Afya Kenya: 1199. "
            "Befrienders Kenya: +254 722 178 177. "
            "Ukiwa hatarini, wasiliana na huduma za dharura au nenda hospitali iliyo karibu."
        ),
        "ki": (
            "Hotline ya wizara ya Afya Kenya: 1199. "
            "Befrienders Kenya: +254 722 178 177. "
            "Ukaimia ndungata, hitiria andu a ndungata cia mbere kana ukire muthibitari wa haria hau."
        ),
    },
    "safety_disclaimer": {
        "en": "I care about supporting you, but I cannot replace help from a trained professional.",
        "sw": "Ninajali kukusaidia, lakini siwezi kuchukua nafasi ya mtaalamu aliyetahiniwa.",
        "ki": "Ndi na wendo wakuhuthikiria, no ndingakorwo murutani wa kuhe wendo wa mutumia murutani.",
    },
    "intense_distress_response": {
        "en": (
            "I'm really glad you reached out – saying you're in this much pain sounds very intense, "
            "and no one should have to hold that alone.\n\n"
            "I can't examine you or give emergency medical care, but we can talk about what you're "
            "going through and what support might help right now.\n\n"
            "Are you in physical pain, emotional pain, or both? And are you somewhere safe at the moment, "
            "or do you feel like you might collapse or be in immediate danger?"
        ),
        "sw": (
            "Nashukuru sana umeniambia – kusema unaumwa sana kunasikika ni kitu kikubwa sana, "
            "na hakuna mtu anayepaswa kubeba hilo peke yake.\n\n"
            "Siwezi kukuangalia au kukupa huduma ya dharura, lakini tunaweza kuzungumza kuhusu unachopitia "
            "na ni msaada gani unaoweza kukusaidia sasa hivi.\n\n"
            "Je, una maumivu ya kimwili, ya kihisia, au vyote? Na je, uko mahali salama sasa hivi, "
            "au unahisi unaweza kuanguka au upo hatarini moja kwa moja?"
        ),
        "ki": (
            "Ni ngwendete guthomithia – kuuga uri na mucii munene wioneka ni undo uihiriire muno, "
            "na guti mundu withikiriire kuheteka undo uyu wiki.\n\n"
            "Ndingikorwo muthomithia kana kuhe wendo wa ndungata, no tungiuga kuhusu uria ure "
            "na ni wendo uiku ungihotaga guthukuhia riro.\n\n"
            "Wina mucii wa mwiri, wa ngoro, kana mariri maria? Na wina handu ha kihooto riro, "
            "kana wihuria uri mukuhia kugua kana gikua hatari riro?"
        ),
    },
    "intent_greeting": {
        "en": "It is good to connect with you. Share whatever is on your mind and we will take it one step at a time.",
        "sw": "Ninafurahi umefika. Tueleze chochote kilicho akilini mwako na tuchukue hatua moja baada ya nyingine.",
        "ki": "Ni ngwendete gukuona. Wirwo kio githi mwondu-inu na tugwithie hamwe hanini hanini.",
    },
    "intent_expressing_overwhelm": {
        "en": "It sounds like everything feels heavy right now. Let us slow things down together and find small supports that feel manageable.",
        "sw": "Inaonekana mambo ni mazito sana sasa. Tuchukue pumzi kidogo na tutafute msaada mdogo unaoweza kudhibiti.",
        "ki": "Ni woneka wina mathina mengi maigiriria. Tuthiririe hamwe na tuguthondeke wendo mutorire wa kukuhuthikiria.",
    },
    "intent_seeking_information": {
        "en": "Thank you for asking for information. I will share guidance from trusted maternal health sources that may help.",
        "sw": "Asante kwa kuuliza taarifa. Nitashiriki mwongozo kutoka vyanzo vinavyoaminika vya afya ya mama ambao unaweza kusaidia.",
        "ki": "Niwega wa kugaatha wendo. Ndikugucokeria utongoria kuuma cianda ciathini cia uthoni wa maitu.",
    },
    "intent_checking_mood": {
        "en": "You can explore your mood with the EPDS check. Let me know when you would like to begin and I will walk with you.",
        "sw": "Unaweza kukagua hisia zako kwa kipimo cha EPDS. Niambie ukitaka kuanza na nitakusaidia hatua kwa hatua.",
        "ki": "No wathanage wendo waku na mwero wa EPDS. Wira ukinya kuigua na ni tugwithie hamwe.",
    },
    "intent_expressing_distress": {
        "en": "I can hear the distress in what you shared. You deserve gentle care while we look at the next steps together.",
        "sw": "Nasikia maumivu katika ulichoshiriki. Unastahili uangalizi wa upole huku tukitazama hatua zinazofuata pamoja.",
        "ki": "Ndikuhurira mwaki muingi muno. Wihotetwo na wendo wa thayu tuthikiriria meci iria itahoka hamwe.",
    },
    "intent_general_support": {
        "en": "Thank you for opening up. I am here to support you with suggestions that respect your pace.",
        "sw": "Asante kwa kufunguka. Niko hapa kukusaidia kwa mapendekezo yanayoheshimu mwendo wako.",
        "ki": "Niwega wa kutuirithia uhoro waku. Ndi haha gukuhe wendo na cegu cia wendo cia guthondekeria mwaki waku.",
    },
    "intent_sharing_positive": {
        "en": "It is wonderful to hear you feeling uplifted. Let us keep building on what is working for you.",
        "sw": "Ni vizuri sana kusikia hali yako ikiwa juu. Tendelee kuimarisha kinachokusaidia.",
        "ki": "Ni githima muno kukuona wina thayu. Tiikanirie gukuongereria indo iria ikugwetera.",
    },
    "intent_sharing_strength": {
        "en": "Noticing your own strength is powerful. We can channel it toward sustainable routines.",
        "sw": "Kutambua nguvu yako ni muhimu. Tunaweza kuielekeza katika ratiba endelevu.",
        "ki": "Kureka hinya waku ni giki kia muoyo. Tuguthondeka nacio kugaikaria wendo wa kihotani.",
    },
    "intent_seeking_practical_support": {
        "en": "Let us map out practical steps and support roles so you feel prepared for the next moments.",
        "sw": "Hebu tuweke hatua za vitendo na majukumu ya msaada ili ujisikie uko tayari kwa hatua zinazofuata.",
        "ki": "Tiikanirie guthondeka meci ya guthii hamwe na wendo wa andu a kukuhuthikiria ukinyitira mbere.",
    },
    "intent_seeking_medical_support": {
        "en": "We can review health guidance and decide when to loop in your clinician so you feel medically supported.",
        "sw": "Tuchunguze mwongozo wa afya na tuone lini umjulishe daktari wako ili ujisikie unaungwa mkono kimatibabu.",
        "ki": "Tigwirie hamwe utongoria wa ithigeri na twone riria wokorwo wamararitie daktari waku ni ugrwo na thirikari ya rugendo.",
    },
    "intent_coping_physical_discomfort": {
        "en": "Let us soothe what your body is feeling and match coping ideas that are gentle yet effective.",
        "sw": "Tupunguze maumivu mwilini na tuchague mbinu za kujituliza ambazo ni laini lakini zinafaa.",
        "ki": "Tigwirie hamwe tugucookeria mwiri waku thayu na tuhote guthondeka njira cia kugucokia hinya ta indo cia muoyo.",
    },
    "intent_managing_relationships": {
        "en": "We can put words to the relationship stress and plan calm ways to ask for what you need.",
        "sw": "Tuweke maneno kuhusu msongo wa mahusiano na kupanga njia za utulivu za kuomba unachohitaji.",
        "ki": "Tigwirie hamwe turutire mwaki wa wendo na tugucookerio njira cianeenete cia kuigua wendo waku.",
    },
    "intent_planning_self_care": {
        "en": "Let us build a self-care plan with small, realistic steps that restore your energy.",
        "sw": "Tupange mpango wa kujihudumia wenye hatua ndogo na halisi zinazokurejeshea nguvu.",
        "ki": "Tiikanirie guthondeka plani ya kugitungata na meci mitetie iria igucookeria hinya waku.",
    },
    "intent_seeking_community_support": {
        "en": "We can explore trusted community and family supports so you do not carry this alone.",
        "sw": "Tuchunguze msaada kutoka kwa jamii na familia unaoiamini ili usibebe mzigo huu peke yako.",
        "ki": "Tigwirie hamwe tuyurire kuhingia andu a mucii na andu a ita aku utige guthii ino uri wika.",
    },
    "epds_low_feedback": {
        "en": "Your score suggests lower emotional strain. Continue checking in with yourself and reach out if your feelings intensify.",
        "sw": "Alama zako zinaonyesha kuwa msongo wa hisia ni mdogo. Endelea kujichunguza na utafute msaada ikiwa hisia zako zitaongezeka.",
        "ki": "Thii na wendo, thibitari ikugirira uhoro waku ni mwega. Rora wonete na uhite wendo ukaona meci iguaga.",
    },
    "epds_moderate_feedback": {
        "en": "Your score suggests moderate emotional strain. It may help to speak with a healthcare provider or counselor about how you're feeling.",
        "sw": "Alama zako zinaonyesha msongo wa hisia wa kiwango cha kati. Inaweza kusaidia kuzungumza na mtaalamu wa afya au mshauri kuhusu unavyojisikia.",
        "ki": "Thibitari ikugirira uhoro waku ni wa hagati. Metha ati uhe mundu wa uthoni kana muthoni wendo ukariagwo uhu.",
    },
    "epds_high_feedback": {
        "en": "Your score suggests high emotional strain. Please connect with a trusted professional or support line as soon as you can.",
        "sw": "Alama zako zinaonyesha msongo wa juu wa hisia. Tafadhali wasiliana na mtaalamu wa kuaminika au huduma ya msaada haraka iwezekanavyo.",
        "ki": "Thibitari ikugirira uhoro wa mawiria ni muno. Hitiria muthomithia kana andu a wendo wa gutiga unhata itho riria uhota.",
    },
}


def translate_phrase(key: str, language: str) -> str:
    lang = ensure_language_code(language)
    phrases = PHRASES.get(key, {})
    return phrases.get(lang, phrases.get("en", ""))


# --- EPDS translations ----------------------------------------------------

EPDS_QUESTION_TRANSLATIONS: Dict[int, Dict[str, str]] = {
    1: {
        "sw": "Nimeweza kucheka na kuona upande wa kuchekesha wa mambo.",
        "ki": "Ndihonokaga kuceka na kuona handu ha gutangaririka ha maundu.",
    },
    2: {
        "sw": "Nimetarajia mambo kwa furaha.",
        "ki": "Ndiaragwitaga na metha ya maundu maria mairia mbere.",
    },
    3: {
        "sw": "Nimejilaumu bila sababu wakati mambo yakienda vibaya.",
        "ki": "Ndinainagia ni niwe uria uthina wikiri, ata hamwe guti kitonyero.",
    },
    4: {
        "sw": "Nimekuwa na wasiwasi bila sababu maalum.",
        "ki": "Ndikorwo ndi na kahindi ka kutiganiria ata guti kitonyero.",
    },
    5: {
        "sw": "Nimehisi hofu au wasiwasi wa ghafla bila sababu nzuri.",
        "ki": "Ndikuria na kuhua kana kuguruka ata guti na ureason.",
    },
    6: {
        "sw": "Mambo yamenilemea kupita kiasi.",
        "ki": "Maundu maria mari muno nginya ndirehe utuki wa kuhonoka nayo.",
    },
    7: {
        "sw": "Nimekuwa nikipoteza usingizi kwa sababu ya huzuni.",
        "ki": "Ndikaga nditia kuragia ta mbere ni uria ndi na kuria kiruru.",
    },
    8: {
        "sw": "Nimehisi huzuni au huzuni nyingi.",
        "ki": "Ndikuria kuri na uhoro wa kumenyaga muthenya muno.",
    },
    9: {
        "sw": "Nimekuwa nikilia mara nyingi kwa sababu ya huzuni.",
        "ki": "Ndikaga ndinumba miririra ni uria ndi na kuria kiruru.",
    },
    10: {
        "sw": "Wazo la kujidhuru limewahi kunijia.",
        "ki": "Ndikuria na wendo wa kugitira kana kuguruka mundu wakwa.",
    },
}

EPDS_OPTION_TRANSLATIONS: Dict[int, List[List[str]]] = {
    1: [
        ["Kama ilivyokuwa kawaida", "Sio sana kama sasa", "Hakika siyo kama zamani", "Sio kabisa"],
        ["Ta tene", "Ti ta tene", "Ti muno ta tene", "Ngwihua tigi"],
    ],
    2: [
        ["Kama zamani", "Kidogo chini kuliko zamani", "Chini kabisa kuliko zamani", "Sio kabisa"],
        ["Ta tene", "Hindi ingi ti ta tene", "Ni thina muno", "Ngwihua tigi"],
    ],
    3: [
        ["Ndiyo, mara nyingi", "Ndiyo, mara nyingine", "Sio mara nyingi", "Hapana, kamwe"],
        ["Ii, hindi ciothe", "Ii, hindi ingi", "Ti miririri", "Aa, tigi"],
    ],
    4: [
        ["Hapana kabisa", "Mara chache sana", "Ndiyo, wakati mwingine", "Ndiyo, mara nyingi"],
        ["Aa, tigi", "Hindi ndogo", "Ii, hindi ingi", "Ii, hindi ciingi"],
    ],
    5: [
        ["Ndiyo, mara nyingi sana", "Ndiyo, wakati mwingine", "Hapana sana", "Hapana kabisa"],
        ["Ii, ciingi muno", "Ii, hindi ingi", "Aa, ti muno", "Aa, tigi"],
    ],
    6: [
        [
            "Ndiyo, mara nyingi siwezi kuhimili",
            "Ndiyo, wakati mwingine nahisi mambo yanazidi",
            "Hapana, mara nyingi nimedhibiti vyema",
            "Hapana, nimeweza kumudu kama kawaida",
        ],
        [
            "Ii, ciingi ndihota kuragia",
            "Ii, hindi ingi maundu ni maria muno",
            "Aa, ciingi ndihota kuthomera",
            "Aa, ndihota ta tene",
        ],
    ],
    7: [
        ["Ndiyo, mara nyingi", "Ndiyo, wakati mwingine", "Sio mara nyingi", "Hapana kabisa"],
        ["Ii, ciingi", "Ii, hindi ingi", "Ti muno", "Aa, tigi"],
    ],
    8: [
        ["Ndiyo, mara nyingi", "Ndiyo, mara kwa mara", "Sio mara nyingi", "Hapana kabisa"],
        ["Ii, ciingi", "Ii, hindi ingi", "Ti miririri", "Aa, tigi"],
    ],
    9: [
        ["Ndiyo, mara nyingi", "Ndiyo, mara kwa mara", "Mara chache", "Hapana, kamwe"],
        ["Ii, ciingi", "Ii, hindi ingi", "Hindi ndogo", "Aa, tigi"],
    ],
    10: [
        ["Ndiyo, mara nyingi", "Wakati mwingine", "Mara chache sana", "Hapana, kamwe"],
        ["Ii, ciingi", "Hindi ingi", "Hindi ndogo", "Aa, tigi"],
    ],
}


def translate_phrase(key: str, language: str) -> str:
    lang = ensure_language_code(language)
    phrases = PHRASES.get(key, {})
    return phrases.get(lang, phrases.get("en", ""))


def translate_epds_question(question_id: int, default_text: str, language: str) -> str:
    lang = ensure_language_code(language)
    if lang == "en":
        return default_text
    localized = EPDS_QUESTION_TRANSLATIONS.get(question_id, {})
    return localized.get(lang, default_text)


def translate_epds_option(question_id: int, option_index: int, default_text: str, language: str) -> str:
    lang = ensure_language_code(language)
    if lang == "en":
        return default_text
    translations = EPDS_OPTION_TRANSLATIONS.get(question_id)
    if not translations:
        return default_text

    if lang == "sw" and option_index < len(translations[0]):
        return translations[0][option_index]
    if lang == "ki" and option_index < len(translations[1]):
        return translations[1][option_index]
    return default_text
