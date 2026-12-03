"""Interface copy, ordered as English, Kannada, Hindi."""

LANGS = ("en", "kn", "hi")


def tr(en, kn, hi):
    return dict(zip(LANGS, (en, kn, hi)))


COPY = {}


def rows(lines):
    for line in lines.strip().splitlines():
        key, en, kn, hi = line.split("|")
        COPY[key] = tr(en, kn, hi)


rows("""
welcome|Choose your language|ನಿಮ್ಮ ಭಾಷೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ|अपनी भाषा चुनें
onboard|A little about you|ನಿಮ್ಮ ಬಗ್ಗೆ ಸ್ವಲ್ಪ ತಿಳಿಸಿ|अपने बारे में थोड़ा बताएं
name|Name (optional)|ಹೆಸರು (ಐಚ್ಛಿಕ)|नाम (वैकल्पिक)
age|Age in completed years|ಪೂರ್ಣಗೊಂಡ ವಯಸ್ಸು (ವರ್ಷಗಳಲ್ಲಿ)|पूरे हुए वर्षों में उम्र
budget|Monthly insurance budget (₹)|ವಿಮೆಗಾಗಿ ಮಾಸಿಕ ಬಜೆಟ್ (₹)|बीमा का मासिक बजट (₹)
hint|How much could you spend on insurance each month? Enter what you can afford to pay, regardless of income.|ಪ್ರತಿ ತಿಂಗಳು ವಿಮೆಗೆ ಎಷ್ಟು ಖರ್ಚು ಮಾಡಬಹುದು? ಆದಾಯ ಎಷ್ಟೇ ಇದ್ದರೂ, ನೀವು ಪಾವತಿಸಬಹುದಾದ ಮೊತ್ತವನ್ನು ನಮೂದಿಸಿ.|आप हर महीने बीमा पर कितना खर्च कर सकते हैं? अपनी आय से अलग, वह रकम लिखें जो आप दे सकते हैं।
unknown|I’m not sure|ನನಗೆ ಖಚಿತವಿಲ್ಲ|मुझे पक्का पता नहीं
continue|Continue|ಮುಂದುವರಿಸಿ|आगे बढ़ें
home|Home|ಮುಖಪುಟ|मुखपृष्ठ
hub|Your insurance guide|ನಿಮ್ಮ ವಿಮಾ ಮಾರ್ಗದರ್ಶಿ|आपका बीमा मार्गदर्शक
intro|Explore protection for yourself and your family, one question at a time.|ಒಂದೊಂದೇ ಪ್ರಶ್ನೆಗೆ ಉತ್ತರಿಸಿ, ನಿಮಗೂ ನಿಮ್ಮ ಕುಟುಂಬಕ್ಕೂ ಸೂಕ್ತ ವಿಮೆಯನ್ನು ಹುಡುಕಿ.|एक-एक सवाल का जवाब देकर अपने और अपने परिवार के लिए बीमा खोजें।
find|Find Insurance|ವಿಮೆ ಹುಡುಕಿ|बीमा खोजें
findsub|Answer a few simple questions.|ಕೆಲವು ಸರಳ ಪ್ರಶ್ನೆಗಳಿಗೆ ಉತ್ತರಿಸಿ.|कुछ आसान सवालों के जवाब दें।
compare|Compare Options|ಆಯ್ಕೆಗಳನ್ನು ಹೋಲಿಸಿ|विकल्पों की तुलना करें
comparesub|See costs and conditions together.|ವೆಚ್ಚ ಮತ್ತು ಷರತ್ತುಗಳನ್ನು ಒಟ್ಟಿಗೆ ನೋಡಿ.|खर्च और शर्तें एक साथ देखें।
saved|Saved Results|ಉಳಿಸಿದ ಫಲಿತಾಂಶಗಳು|सहेजे गए परिणाम
savedsub|Revisit options from this session.|ಈ ಅವಧಿಯಲ್ಲಿ ಉಳಿಸಿದ ಆಯ್ಕೆಗಳನ್ನು ನೋಡಿ.|इस सत्र में सहेजे विकल्प देखें।
assistant|Ask the Assistant|ಸಹಾಯಕನನ್ನು ಕೇಳಿ|सहायक से पूछें
assistantsub|Get help with the finder.|ವಿಮೆ ಹುಡುಕಲು ನೆರವು ಪಡೆಯಿರಿ.|बीमा खोजने में मदद लें।
demo|Practice catalogue · Fictional insurance examples|ಅಭ್ಯಾಸದ ಪಟ್ಟಿ · ಕಾಲ್ಪನಿಕ ವಿಮಾ ಉದಾಹರಣೆಗಳು|अभ्यास सूची · काल्पनिक बीमा उदाहरण
practice|Practice only. These examples have no government benefits or application route.|ಅಭ್ಯಾಸಕ್ಕೆ ಮಾತ್ರ. ಈ ಉದಾಹರಣೆಗಳಿಗೆ ಸರ್ಕಾರಿ ಸೌಲಭ್ಯ ಅಥವಾ ಅರ್ಜಿ ಸಲ್ಲಿಕೆ ಇಲ್ಲ.|केवल अभ्यास के लिए। इन उदाहरणों में सरकारी लाभ या आवेदन की सुविधा नहीं है।
country|India|ಭಾರತ|भारत
privacy|Private session · clears after 30 minutes of inactivity|ಖಾಸಗಿ ಅವಧಿ · ೩೦ ನಿಮಿಷ ನಿಷ್ಕ್ರಿಯವಾಗಿದ್ದರೆ ಅಳಿಸಲಾಗುತ್ತದೆ|निजी सत्र · 30 मिनट निष्क्रिय रहने पर मिट जाएगा
profile|Edit your details|ನಿಮ್ಮ ವಿವರ ಬದಲಿಸಿ|विवरण बदलें
reset|Start over|ಮತ್ತೆ ಪ್ರಾರಂಭಿಸಿ|फिर से शुरू करें
back|Back|ಹಿಂದಕ್ಕೆ|पीछे
edit|Change answers|ಉತ್ತರ ಬದಲಿಸಿ|जवाब बदलें
invalid|Check the highlighted form. Enter a valid answer or choose an option.|ನಮೂದಿಸಿದ ಉತ್ತರ ಪರಿಶೀಲಿಸಿ ಅಥವಾ ಒಂದು ಆಯ್ಕೆ ಆರಿಸಿ.|जवाब जाँचें या कोई विकल्प चुनें।
type|What protection are you looking for?|ನಿಮಗೆ ಯಾವ ರೀತಿಯ ವಿಮೆ ಬೇಕು?|आप किस तरह का बीमा खोज रहे हैं?
life|Life insurance|ಜೀವ ವಿಮೆ|जीवन बीमा
accident|Accident insurance|ಅಪಘಾತ ವಿಮೆ|दुर्घटना बीमा
health|Health insurance|ಆರೋಗ್ಯ ವಿಮೆ|स्वास्थ्य बीमा
resident|Do you live in Karnataka?|ನೀವು ಕರ್ನಾಟಕದಲ್ಲಿ ವಾಸಿಸುತ್ತೀರಾ?|क्या आप कर्नाटक में रहते हैं?
worker|Do you work in Karnataka?|ನೀವು ಕರ್ನಾಟಕದಲ್ಲಿ ಕೆಲಸ ಮಾಡುತ್ತೀರಾ?|क्या आप कर्नाटक में काम करते हैं?
yes|Yes|ಹೌದು|हाँ
no|No|ಇಲ್ಲ|नहीं
answer|Type an answer|ಉತ್ತರವನ್ನು ಟೈಪ್ ಮಾಡಿ|जवाब लिखें
tap|Choose an answer|ಒಂದು ಉತ್ತರ ಆರಿಸಿ|एक जवाब चुनें
respond|Use this answer|ಈ ಉತ್ತರ ಬಳಸಿ|यह जवाब इस्तेमाल करें
results|Your results|ನಿಮ್ಮ ಫಲಿತಾಂಶಗಳು|आपके परिणाम
potential|Potential match based on your answers|ನಿಮ್ಮ ಉತ್ತರಗಳ ಆಧಾರದ ಮೇಲೆ ಸಂಭಾವ್ಯ ಹೊಂದಾಣಿಕೆ|आपके जवाबों के आधार पर संभावित मिलान
more|More information needed|ಹೆಚ್ಚಿನ ಮಾಹಿತಿ ಅಗತ್ಯ|और जानकारी चाहिए
supported|Conditions your answers support|ನಿಮ್ಮ ಉತ್ತರಗಳಿಗೆ ಹೊಂದುವ ಷರತ್ತುಗಳು|आपके जवाबों से मेल खाती शर्तें
pending|Still to confirm|ಇನ್ನೂ ಖಚಿತಪಡಿಸಬೇಕಿದೆ|अभी पुष्टि करनी है
none|None|ಯಾವುದೂ ಇಲ್ಲ|कोई नहीं
empty|No matches in this catalogue. The catalogue may be incomplete.|ಈ ಪಟ್ಟಿಯಲ್ಲಿ ಹೊಂದಾಣಿಕೆ ಇಲ್ಲ. ಪಟ್ಟಿ ಅಪೂರ್ಣವಾಗಿರಬಹುದು.|इस सूची में मिलान नहीं मिला। सूची अधूरी हो सकती है।
help|Explore the official myScheme portal|ಅಧಿಕೃತ myScheme ತಾಣ ನೋಡಿ|आधिकारिक myScheme पोर्टल देखें
details|Scheme details|ಯೋಜನೆಯ ವಿವರಗಳು|योजना का विवरण
overview|Overview and benefits|ಪರಿಚಯ ಮತ್ತು ಪ್ರಯೋಜನಗಳು|परिचय और लाभ
rules|Eligibility conditions|ಅರ್ಹತಾ ಷರತ್ತುಗಳು|पात्रता की शर्तें
all|All of these|ಇವೆಲ್ಲವೂ|ये सभी
any|Any one of these|ಇವುಗಳಲ್ಲಿ ಯಾವುದಾದರೂ ಒಂದು|इनमें से कोई एक
cost|Premium and frequency|ಕಂತು ಮತ್ತು ಪಾವತಿ ಅವಧಿ|प्रीमियम और भुगतान अवधि
unverified|Verified cost unavailable|ದೃಢೀಕೃತ ವೆಚ್ಚ ಲಭ್ಯವಿಲ್ಲ|सत्यापित खर्च उपलब्ध नहीं
docs|Documents and information|ದಾಖಲೆಗಳು ಮತ್ತು ಮಾಹಿತಿ|दस्तावेज़ और जानकारी
mandatory|Mandatory|ಕಡ್ಡಾಯ|अनिवार्य
conditional|Conditional|ಷರತ್ತಿಗೆ ಒಳಪಟ್ಟಿದೆ|सशर्त
steps|Application steps|ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ಕ್ರಮ|आवेदन के चरण
source|Source and review|ಮೂಲ ಮತ್ತು ಪರಿಶೀಲನೆ|स्रोत और समीक्षा
review|Last reviewed|ಕೊನೆಯ ಪರಿಶೀಲನೆ|अंतिम समीक्षा
fiction|Fictional training record|ಕಾಲ್ಪನಿಕ ಅಭ್ಯಾಸದ ದಾಖಲೆ|काल्पनिक अभ्यास रिकॉर्ड
open|Official application route|ಅಧಿಕೃತ ಅರ್ಜಿ ಮಾರ್ಗ|आधिकारिक आवेदन मार्ग
save|Save result|ಫಲಿತಾಂಶ ಉಳಿಸಿ|परिणाम सहेजें
remove|Remove saved result|ಉಳಿಸಿದ ಫಲಿತಾಂಶ ತೆಗೆದುಹಾಕಿ|सहेजा परिणाम हटाएं
nosave|Save an option from its details to find it here during this session.|ಈ ಅವಧಿಯಲ್ಲಿ ಇಲ್ಲಿ ನೋಡಲು ಯೋಜನೆಯ ವಿವರಗಳಿಂದ ಉಳಿಸಿ.|इस सत्र में यहाँ देखने के लिए विवरण पृष्ठ से विकल्प सहेजें।
pick|Select up to three options|ಮೂರು ಆಯ್ಕೆಗಳವರೆಗೆ ಆರಿಸಿ|तीन विकल्प तक चुनें
noanswers|Begin the finder to see options.|ಆಯ್ಕೆಗಳನ್ನು ನೋಡಲು ಹುಡುಕಾಟ ಪ್ರಾರಂಭಿಸಿ.|विकल्प देखने के लिए खोज शुरू करें।
why|Why this appeared|ಇದು ಕಾಣಲು ಕಾರಣ|यह क्यों दिखा
whytext|This protection fits your selection and your answers leave a possible eligibility route open.|ಈ ರಕ್ಷಣೆ ನಿಮ್ಮ ಆಯ್ಕೆಗೆ ಹೊಂದುತ್ತದೆ ಮತ್ತು ನಿಮ್ಮ ಉತ್ತರಗಳ ಪ್ರಕಾರ ಅರ್ಹತೆಗೆ ಅವಕಾಶವಿದೆ.|यह सुरक्षा आपके चयन से मेल खाती है और आपके जवाबों के आधार पर पात्रता की संभावना है।
disclaimer|The scheme provider makes the final eligibility and approval decision.|ಅರ್ಹತೆ ಮತ್ತು ಅನುಮೋದನೆಯನ್ನು ಯೋಜನೆ ಒದಗಿಸುವ ಸಂಸ್ಥೆ ನಿರ್ಧರಿಸುತ್ತದೆ.|पात्रता और मंजूरी का अंतिम निर्णय योजना प्रदाता करता है।
listen|Listen / replay|ಆಲಿಸಿ / ಮತ್ತೆ ಆಲಿಸಿ|सुनें / फिर सुनें
mic|Speak an answer|ಉತ್ತರ ಹೇಳಿ|बोलकर जवाब दें
heard|Check the recognized words, edit if needed, then confirm.|ಗುರುತಿಸಿದ ಪದಗಳನ್ನು ಪರಿಶೀಲಿಸಿ, ಬೇಕಾದರೆ ತಿದ್ದಿ, ದೃಢೀಕರಿಸಿ.|पहचाने गए शब्द जाँचें, ज़रूरत हो तो बदलें और पुष्टि करें।
unavailable|Voice unavailable in this language or device. Use the buttons or type.|ಈ ಭಾಷೆ ಅಥವಾ ಸಾಧನದಲ್ಲಿ ಧ್ವನಿ ಲಭ್ಯವಿಲ್ಲ. ಬಟನ್ ಬಳಸಿ ಅಥವಾ ಟೈಪ್ ಮಾಡಿ.|इस भाषा या डिवाइस में आवाज़ उपलब्ध नहीं है। बटन इस्तेमाल करें या लिखें।
listening|Listening…|ಆಲಿಸುತ್ತಿದೆ…|सुन रहा है…
speaking|Speaking…|ಹೇಳುತ್ತಿದೆ…|बोल रहा है…
voiceprivacy|Optional speech may be processed by your browser’s speech provider.|ಐಚ್ಛಿಕ ಧ್ವನಿಯನ್ನು ನಿಮ್ಮ ಬ್ರೌಸರ್‌ನ ಧ್ವನಿ ಸೇವೆ ಸಂಸ್ಕರಿಸಬಹುದು.|वैकल्पिक आवाज़ आपके ब्राउज़र की वाणी सेवा संसाधित कर सकती है।
matching|Checking options…|ಆಯ್ಕೆ ಪರಿಶೀಲಿಸಲಾಗುತ್ತಿದೆ…|विकल्प जाँचे जा रहे हैं…
faq1|What does a potential match mean?|ಸಂಭಾವ್ಯ ಹೊಂದಾಣಿಕೆ ಎಂದರೇನು?|संभावित मिलान का क्या मतलब है?
faq1a|Your answers meet the listed checks. Confirm current rules with the provider before applying.|ನಿಮ್ಮ ಉತ್ತರಗಳು ಪಟ್ಟಿಯ ಷರತ್ತುಗಳಿಗೆ ಹೊಂದುತ್ತವೆ. ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ಮುನ್ನ ಸಂಸ್ಥೆಯೊಂದಿಗೆ ನಿಯಮಗಳನ್ನು ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ.|आपके जवाब सूची की शर्तों से मेल खाते हैं। आवेदन से पहले प्रदाता से मौजूदा नियमों की पुष्टि करें।
faq2|What if I don’t know an answer?|ಉತ್ತರ ಗೊತ್ತಿಲ್ಲದಿದ್ದರೆ ಏನು ಮಾಡಬೇಕು?|अगर मुझे जवाब न पता हो तो?
faq2a|Choose “I’m not sure”. Results show which conditions still need confirmation.|“ನನಗೆ ಖಚಿತವಿಲ್ಲ” ಆಯ್ಕೆ ಮಾಡಿ. ಇನ್ನೂ ಖಚಿತಪಡಿಸಬೇಕಾದ ಷರತ್ತುಗಳನ್ನು ಫಲಿತಾಂಶದಲ್ಲಿ ನೋಡಿ.|“मुझे पक्का पता नहीं” चुनें। परिणाम में पुष्टि के लिए बाकी शर्तें दिखेंगी।
faq3|How is my budget used?|ನನ್ನ ಬಜೆಟ್ ಅನ್ನು ಹೇಗೆ ಬಳಸಲಾಗುತ್ತದೆ?|मेरे बजट का उपयोग कैसे होता है?
faq3a|Where a premium is verified, we compare its monthly equivalent with your budget. Budget does not decide eligibility.|ದೃಢೀಕೃತ ಕಂತಿನ ಮಾಸಿಕ ಸರಾಸರಿಯನ್ನು ನಿಮ್ಮ ಬಜೆಟ್ ಜೊತೆ ಹೋಲಿಸುತ್ತೇವೆ. ಬಜೆಟ್ ಅರ್ಹತೆಯನ್ನು ನಿರ್ಧರಿಸುವುದಿಲ್ಲ.|सत्यापित प्रीमियम का मासिक औसत आपके बजट से मिलाया जाता है। बजट पात्रता तय नहीं करता।
within|Within your monthly budget on average|ಸರಾಸರಿಯಾಗಿ ನಿಮ್ಮ ಮಾಸಿಕ ಬಜೆಟ್ ಒಳಗೆ|औसतन आपके मासिक बजट के भीतर
over|Above your monthly budget on average|ಸರಾಸರಿಯಾಗಿ ನಿಮ್ಮ ಮಾಸಿಕ ಬಜೆಟ್ ಮೀರುತ್ತದೆ|औसतन आपके मासिक बजट से अधिक
monthly|Monthly|ಮಾಸಿಕ|मासिक
annual|Annual|ವಾರ್ಷಿಕ|वार्षिक
skip|Skip to content|ವಿಷಯಕ್ಕೆ ಹೋಗಿ|मुख्य सामग्री पर जाएं
error|This page is unavailable. Return home and try again.|ಈ ಪುಟ ಲಭ್ಯವಿಲ್ಲ. ಮುಖಪುಟಕ್ಕೆ ಹೋಗಿ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.|यह पृष्ठ उपलब्ध नहीं है। मुखपृष्ठ पर जाकर फिर कोशिश करें।
expired|Your session changed or expired. Open the page again.|ನಿಮ್ಮ ಅವಧಿ ಬದಲಾಗಿದೆ ಅಥವಾ ಮುಗಿದಿದೆ. ಪುಟ ಮತ್ತೆ ತೆರೆಯಿರಿ.|आपका सत्र बदला या समाप्त हुआ। पृष्ठ फिर खोलें।
language|Language|ಭಾಷೆ|भाषा
""")

COPY["topicinput"] = tr(
    "Type or speak one of the questions above",
    "ಮೇಲಿನ ಪ್ರಶ್ನೆಗಳಲ್ಲಿ ಒಂದನ್ನು ಟೈಪ್ ಮಾಡಿ ಅಥವಾ ಹೇಳಿ",
    "ऊपर दिए गए सवालों में से एक लिखें या बोलें",
)

rows("""
greeting|Welcome to Suraksha! Please choose Kannada, English, or Hindi.|ಸುರಕ್ಷಾಗೆ ಸ್ವಾಗತ! ದಯವಿಟ್ಟು ಕನ್ನಡ, ಇಂಗ್ಲಿಷ್ ಅಥವಾ ಹಿಂದಿ ಆಯ್ಕೆಮಾಡಿ.|सुरक्षा में आपका स्वागत है! कृपया कन्नड़, अंग्रेज़ी या हिन्दी चुनें।
ask_name|What name would you like us to use? You can leave it blank.|ನಿಮ್ಮನ್ನು ಯಾವ ಹೆಸರಿನಿಂದ ಕರೆಯಲಿ? ಬೇಕಿದ್ದರೆ ಖಾಲಿ ಬಿಡಿ.|हम आपको किस नाम से बुलाएँ? चाहें तो खाली छोड़ें।
ask_age|How old are you in completed years?|ನಿಮಗೆ ಎಷ್ಟು ವರ್ಷ ತುಂಬಿದೆ?|आपकी उम्र पूरे वर्षों में कितनी है?
ask_budget|How much could you pay for insurance each month, in rupees? You can choose “I’m not sure”.|ಪ್ರತಿ ತಿಂಗಳು ವಿಮೆಗೆ ಎಷ್ಟು ರೂಪಾಯಿ ಪಾವತಿಸಬಹುದು? “ನನಗೆ ಖಚಿತವಿಲ್ಲ” ಎಂದೂ ಆಯ್ಕೆಮಾಡಬಹುದು.|आप हर महीने बीमा के लिए कितने रुपये दे सकते हैं? आप “मुझे पक्का पता नहीं” भी चुन सकते हैं।
checkanswer|Review my answer|ನನ್ನ ಉತ್ತರ ಪರಿಶೀಲಿಸಿ|मेरा जवाब जाँचें
confirmanswer|Confirm and continue|ದೃಢೀಕರಿಸಿ ಮುಂದುವರಿಸಿ|पुष्टि करके आगे बढ़ें
correct|Edit this answer|ಈ ಉತ್ತರ ತಿದ್ದಿ|यह जवाब बदलें
checkquestion|Is this answer correct?|ಈ ಉತ್ತರ ಸರಿಯೇ?|क्या यह जवाब सही है?
noname|Continue without a name|ಹೆಸರಿಲ್ಲದೆ ಮುಂದುವರಿಸಿ|बिना नाम के आगे बढ़ें
step|Question|ಪ್ರಶ್ನೆ|सवाल
potential|Potentially relevant|ನಿಮಗೆ ಸಂಬಂಧಿಸಿರಬಹುದು|संभावित रूप से प्रासंगिक
more|More information needed|ಹೆಚ್ಚಿನ ಮಾಹಿತಿ ಅಗತ್ಯ|और जानकारी चाहिए
limits|Limits and important conditions|ಮಿತಿಗಳು ಮತ್ತು ಮುಖ್ಯ ಷರತ್ತುಗಳು|सीमाएँ और ज़रूरी शर्तें
officialcheck|Please confirm with the official source.|ದಯವಿಟ್ಟು ಅಧಿಕೃತ ಮೂಲದಲ್ಲಿ ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ.|कृपया आधिकारिक स्रोत से पुष्टि करें।
personalcheck|Your individual status, applicable documents and exact cover|ನಿಮ್ಮ ವೈಯಕ್ತಿಕ ಅರ್ಹತೆ, ಅನ್ವಯಿಸುವ ದಾಖಲೆಗಳು ಮತ್ತು ನಿಖರ ರಕ್ಷಣೆ|आपकी व्यक्तिगत स्थिति, लागू दस्तावेज़ और सटीक कवरेज
freecover|Government-funded. No beneficiary premium.|ಸರ್ಕಾರಿ ಅನುದಾನಿತ. ಫಲಾನುಭವಿಗೆ ವಿಮಾ ಕಂತು ಇಲ್ಲ.|सरकार द्वारा वित्तपोषित। लाभार्थी का कोई प्रीमियम नहीं।
""")
COPY['review'] = tr('Official sources last checked','ಅಧಿಕೃತ ಮೂಲಗಳ ಕೊನೆಯ ಪರಿಶೀಲನೆ','आधिकारिक स्रोतों की अंतिम जाँच')
COPY['digits'] = tr('Enter digits, for example 35 or 500. You can edit recognized words before confirming.','35 ಅಥವಾ 500 ರಂತೆ ಅಂಕಿಗಳನ್ನು ಬಳಸಿ. ದೃಢೀಕರಿಸುವ ಮುನ್ನ ಗುರುತಿಸಿದ ಪದಗಳನ್ನು ತಿದ್ದಬಹುದು.','35 या 500 जैसे अंक लिखें। पुष्टि से पहले पहचाने गए शब्द बदल सकते हैं।')
rows("""
ask_name|What is your name?|ನಿಮ್ಮ ಹೆಸರೇನು?|आपका नाम क्या है?
name|Name|ಹೆಸರು|नाम
directory|Explore all schemes|ಎಲ್ಲಾ ಯೋಜನೆಗಳನ್ನು ನೋಡಿ|सभी योजनाएँ देखें
categories|Insurance categories|ವಿಮಾ ವಿಭಾಗಗಳು|बीमा श्रेणियाँ
hero2|Find the Right Government Insurance Protection for You|ನಿಮಗೆ ಸೂಕ್ತವಾದ ಸರ್ಕಾರಿ ವಿಮಾ ರಕ್ಷಣೆಯನ್ನು ಹುಡುಕಿ|अपने लिए सही सरकारी बीमा सुरक्षा खोजें
desc2|Discover verified government insurance and protection schemes based on your age, needs, and budget.|ನಿಮ್ಮ ವಯಸ್ಸು, ಅಗತ್ಯ ಮತ್ತು ಬಜೆಟ್ ಆಧರಿಸಿ ಸರ್ಕಾರಿ ವಿಮಾ ಯೋಜನೆಗಳನ್ನು ಹುಡುಕಿ.|अपनी उम्र, ज़रूरत और बजट के आधार पर सत्यापित सरकारी बीमा योजनाएँ खोजें।
featured|Featured schemes|ಪ್ರಮುಖ ಯೋಜನೆಗಳು|प्रमुख योजनाएँ
eligibility|Check my eligibility|ನನ್ನ ಅರ್ಹತೆ ಪರಿಶೀಲಿಸಿ|मेरी पात्रता जाँचें
how|How Suraksha works|ಸುರಕ್ಷಾ ಹೇಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ|सुरक्षा कैसे काम करता है
trust|Sources and privacy|ಮೂಲಗಳು ಮತ್ತು ಗೌಪ್ಯತೆ|स्रोत और गोपनीयता
helpdesk|Help and contact|ಸಹಾಯ ಮತ್ತು ಸಂಪರ್ಕ|सहायता और संपर्क
privacy2|Discovery uses a temporary session. Share documents only with the official provider.|ಹುಡುಕಾಟಕ್ಕೆ ತಾತ್ಕಾಲಿಕ ಅವಧಿ ಬಳಸಲಾಗುತ್ತದೆ. ದಾಖಲೆಗಳನ್ನು ಅಧಿಕೃತ ಸಂಸ್ಥೆಗೆ ಮಾತ್ರ ನೀಡಿ.|खोज के लिए अस्थायी सत्र है। दस्तावेज़ केवल आधिकारिक प्रदाता को दें।
contact2|For scheme-specific help or feedback, use the administering department’s official page below.|ಯೋಜನೆಯ ಸಹಾಯ ಅಥವಾ ಪ್ರತಿಕ್ರಿಯೆಗಾಗಿ ಕೆಳಗಿನ ಇಲಾಖೆಯ ಅಧಿಕೃತ ಪುಟ ಬಳಸಿ.|योजना सहायता या प्रतिक्रिया के लिए नीचे विभाग का आधिकारिक पृष्ठ खोलें।
allopts|All|ಎಲ್ಲಾ|सभी
search|Search by scheme name|ಯೋಜನೆಯ ಹೆಸರನ್ನು ಹುಡುಕಿ|योजना का नाम खोजें
jurisdiction|Government|ಸರ್ಕಾರ|सरकार
Central|Central|ಕೇಂದ್ರ|केंद्र
Karnataka|Karnataka|ಕರ್ನಾಟಕ|कर्नाटक
status|Programme status|ಯೋಜನೆಯ ಸ್ಥಿತಿ|योजना की स्थिति
active|Active|ಸಕ್ರಿಯ|सक्रिय
discontinued|Discontinued|ಸ್ಥಗಿತಗೊಂಡಿದೆ|बंद
suspended|Temporarily suspended|ತಾತ್ಕಾಲಿಕ ಸ್ಥಗಿತ|अस्थायी रूप से स्थगित
unverified|Unverified|ಪರಿಶೀಲನೆ ಬಾಕಿ|सत्यापन बाकी
farmer|Farmers|ರೈತರು|किसान
crop|Crop insurance|ಬೆಳೆ ವಿಮೆ|फसल बीमा
women|Women|ಮಹಿಳೆಯರು|महिलाएँ
senior|Senior citizens|ಹಿರಿಯ ನಾಗರಿಕರು|वरिष्ठ नागरिक
worker|Workers|ಕಾರ್ಮಿಕರು|श्रमिक
employee|Employees|ನೌಕರರು|कर्मचारी
child|Children|ಮಕ್ಕಳು|बच्चे
askfree|Ask about a scheme, cost, eligibility or application|ಯೋಜನೆ, ವೆಚ್ಚ, ಅರ್ಹತೆ ಅಥವಾ ಅರ್ಜಿ ಕುರಿತು ಕೇಳಿ|योजना, खर्च, पात्रता या आवेदन के बारे में पूछें
nofact|I couldn’t verify an answer to that question in this catalogue. Try a scheme name or check its official information.|ಈ ಪ್ರಶ್ನೆಗೆ ಪಟ್ಟಿಯಲ್ಲಿ ದೃಢೀಕೃತ ಉತ್ತರ ಸಿಗಲಿಲ್ಲ. ಯೋಜನೆಯ ಹೆಸರು ಬಳಸಿ ಅಥವಾ ಅಧಿಕೃತ ಮಾಹಿತಿ ನೋಡಿ.|सूची में इस सवाल का सत्यापित जवाब नहीं मिला। योजना का नाम लिखें या आधिकारिक जानकारी देखें।
""")

COPY['Kerala']=tr('Kerala','ಕೇರಳ','केरल')
rows("""
band|Age group|ವಯೋವರ್ಗ|आयु वर्ग
tracking|Check application status on the official portal|ಅಧಿಕೃತ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಅರ್ಜಿಯ ಸ್ಥಿತಿ ನೋಡಿ|आधिकारिक पोर्टल पर आवेदन की स्थिति देखें
guidance|Official service guidance|ಅಧಿಕೃತ ಸೇವಾ ಮಾರ್ಗದರ್ಶನ|आधिकारिक सेवा मार्गदर्शन
feedback|Feedback|ಪ್ರತಿಕ್ರಿಯೆ|प्रतिक्रिया
about|About Suraksha|ಸುರಕ್ಷಾ ಕುರಿತು|सुरक्षा के बारे में
abouttext|Suraksha is an independent student project that helps people discover public protection programmes. Only the provider can enrol an applicant.|ಸುರಕ್ಷಾ ಸಾರ್ವಜನಿಕ ರಕ್ಷಣಾ ಯೋಜನೆಗಳನ್ನು ಹುಡುಕಲು ನೆರವಾಗುವ ಸ್ವತಂತ್ರ ವಿದ್ಯಾರ್ಥಿ ಯೋಜನೆ. ನೋಂದಣಿಯನ್ನು ಅಧಿಕೃತ ಸಂಸ್ಥೆಯೇ ಮಾಡುತ್ತದೆ.|सुरक्षा सार्वजनिक सुरक्षा योजनाएँ खोजने के लिए एक स्वतंत्र छात्र परियोजना है। केवल आधिकारिक प्रदाता नामांकन कर सकता है।
helpful|Was this guide helpful?|ಈ ಮಾರ್ಗದರ್ಶಿ ಸಹಾಯಕವಾಗಿತ್ತೇ?|क्या यह मार्गदर्शिका उपयोगी थी?
thanks|Thank you for your feedback.|ನಿಮ್ಮ ಪ್ರತಿಕ್ರಿಯೆಗೆ ಧನ್ಯವಾದಗಳು.|आपकी प्रतिक्रिया के लिए धन्यवाद।
""")

COPY["digits"]=tr("Use digits, for example 35 or 500. Edit the answer, then tap Continue.","35 ಅಥವಾ 500 ರಂತೆ ಅಂಕಿಗಳನ್ನು ಬಳಸಿ. ಉತ್ತರ ತಿದ್ದಿ ಮುಂದುವರಿಸಿ ಒತ್ತಿ.","35 या 500 जैसे अंक लिखें। जवाब जाँचकर आगे बढ़ें दबाएँ।")
COPY["jointcheck"]=tr("These programmes provide different types of protection. Confirm simultaneous enrolment with each provider.","ಈ ಯೋಜನೆಗಳು ವಿಭಿನ್ನ ರಕ್ಷಣೆ ನೀಡುತ್ತವೆ. ಏಕಕಾಲದ ನೋಂದಣಿ ಬಗ್ಗೆ ಪ್ರತಿ ಸಂಸ್ಥೆಯಲ್ಲಿ ಪರಿಶೀಲಿಸಿ.","इन योजनाओं में अलग तरह की सुरक्षा मिलती है। एक साथ नामांकन की पुष्टि संबंधित प्रदाताओं से करें।")
