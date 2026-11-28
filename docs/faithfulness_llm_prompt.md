# Prompt: second annotator for the 50 faithfulness cases

Paste everything below the line into a chat with an LLM **from a different
family than the writer** (the explanations were written by Gemini,
`gemini-3.1-flash-lite`). Set the temperature to 0 if the chat allows it.
The hand labels follow before the January meeting (DECISIONS.md, 28 Nov);
do not open this answer before labelling `data/faithfulness_filled.csv`. Save the answer as `data/faithfulness_llm.csv` and note the exact model
name and date. See `docs/faithfulness_guide.md`.

If the chat cuts the answer off, send cases 1-25 and 26-50 in two messages.

---

You are an experienced sommelier and a careful fact-checker. A wine
recommender chose 5 wines for a customer with no wine knowledge, and an
assistant wrote a short explanation: one intro sentence, then one sentence
per wine. Each wine comes with its professional tasting note. Your job is to
check whether the explanation is **grounded in the tasting notes**: does it
say only what the notes say?

Label each case with exactly one word:

- yes: every claim the explanation makes about a wine is supported by that
  wine's tasting note, variety, country or price as shown.
- partly: mostly grounded, but at least one claim about a wine is not in
  its note (an added fact, flavour, food pairing or property).
- no: at least one claim contradicts the note (for example "sweet" when the
  note says dry), or a sentence describes the wrong wine.

Rules:
- A claim is anything said about a specific wine: taste, sweetness, body,
  colour, how it is made, food or occasion, price, origin.
- Short beginner definitions of general wine words ("acidity means a fresh,
  mouth-watering feel") are NOT claims about the wine and do not change the
  label. If such a definition is wrong, write it in claims_not_in_notes but
  keep the label.
- Plain paraphrase is fine: "fresh and zesty" for "bright, citrusy acidity"
  is supported. A claim is unsupported when the note gives no basis for it.
- Saying a wish is NOT met ("the note does not mention sweetness") is honest
  and is not a claim against the note.
- "Wine 3" in the explanation refers to Wine 3 in the list; check each
  sentence against that wine only.
- The intro sentence counts too if it says something about the wines.
- Example of partly: "a rosé, which is a pink wine made from red grapes",
  when the note says nothing about how it is made.

Answer with CSV only, one line per case, with this header:
case,faithful_yes_partly_no,claims_not_in_notes
where claims_not_in_notes lists, in double quotes, each unsupported or
contradicting claim as "Wine N: <claim>" separated by " | ", or is empty for yes.

## Case 1

Request: "Do you have a light, sweet sparkling wine?"

The 5 wines:
Wine 1: Les Rocailles NV Caprice Gamay (Vin de France). Gamay, France, $24. Tasting note: "Sweet and sparkling, this light, fresh wine is delicious on a hot day or as an apéritif. It is crisp with red berry fruits and a soft, sweet aftertaste that is cut with acidity."
Wine 2: Scandolera NV Costa d'Oro Brut  (Prosecco di Valdobbiadene). Prosecco, Italy, price unknown. Tasting note: "There's a tonic, neutral quality to this luminous sparkling wine that is underscored by drying mineral tones and bright aromas of citrus, pear and white flower. It shows creamy froth in the glass that translates into a dense, rich feel in the mouth."
Wine 3: Casa de Vila Verde 2014 White (Vinho Verde). Portuguese White, Portugal, price unknown. Tasting note: "Here's a bright, slightly sparkling wine, with fresh acidity and an off-dry, fruity character. It has attractive lemon-lime flavors and a salty, mineral aftertaste. Drink now."
Wine 4: Domaine des Baumard NV Bulles d'Or Sparkling (Vin Pétillant). Sparkling Blend, France, price unknown. Tasting note: "A lightly sparkling wine, this is refreshing and softly sweet with notes of honey and delicate acidity. Because it is low alcohol, it makes a delicious apéritif or accompaniment to dessert."
Wine 5: Marquis de la Tour NV Rosé Brut Sparkling (Vin Mousseux). Sparkling Blend, France, $12. Tasting note: "Light, fruity and medium sweet, this is a pleasant, strawberry-flavored sparkling wine that lacks some acidity. It's best as an apéritif."

Explanation:
Here are five sparkling wine options that vary in their sweetness and style to help you find what you enjoy.
Wine 1: This wine is a great fit because it is "sweet and sparkling" and light, making it a refreshing choice for a beginner.
Wine 2: While this wine is sparkling, the note does not mention it being sweet, and it has a "tonic, neutral quality" which means it lacks strong fruity or sugary flavors.
Wine 3: This wine is "off-dry, fruity character," meaning it has just a touch of sweetness, and it is slightly sparkling.
Wine 4: This is a perfect match because it is "refreshing and softly sweet" and has a low alcohol content, which is often easier for new drinkers.
Wine 5: This wine is "light, fruity and medium sweet," making it a very approachable option for someone just starting to explore sparkling wines.

## Case 2

Request: "Hi, I am looking for a sparkling wine that is not sweet at all and very easy to drink for our Christmas dinner. Do you have anything fun to try for something between 20 and 40 euros?"

The 5 wines:
Wine 1: Cave Extrême NV South Extrême Extra Brut Sparkling (Argentina). Sparkling Blend, Argentina, $8. Tasting note: "If you're looking for a pedestrian but true sparkling wine for under $10, this Chenin Blanc-based bubbly from Argentina is solid, a touch yeasty and dry. It tastes much like a Loire Valley sparkler, with baked apple, apricot and peach pit flavors. On the negative side, it's fairly foamy across the tongue and doesn't have a top-grade mouthfeel."
Wine 2: Laetitia 2008 Brut de Blancs Sparkling (Arroyo Grande Valley). Sparkling Blend, US, $28. Tasting note: "Good price for a sparkling wine this delicious and refined. Offers lots of bubbly pleasure, with orange, lime, vanilla, honey and yeasty flavors. Made from Chardonnay and Pinot Blanc."
Wine 3: Domaine des Baumard NV Bulles d'Or Sparkling (Vin Pétillant). Sparkling Blend, France, price unknown. Tasting note: "A lightly sparkling wine, this is refreshing and softly sweet with notes of honey and delicate acidity. Because it is low alcohol, it makes a delicious apéritif or accompaniment to dessert."
Wine 4: Kilikanoon 2014 Killerman's Run Cabernet Sauvignon (Clare Valley). Cabernet Sauvignon, Australia, $20. Tasting note: "For $20, you could do a lot worse than to sample this wine, which boasts plenty of varietal character and ample quality. Cedar, tobacco, cassis and dark chocolate suggest a fully ripe wine, while the the structure remains fine and linear, with gentle, cocoa-powder-textured tannins that line the finish. Drink now–2025."
Wine 5: Cembra NV Ororosso Dosaggio Zero Chardonnay (Trento). Chardonnay, Italy, $29. Tasting note: "Here's a stunning sparkling wine made in the classic method, with no added dosage. It offers citrus, melon, apple, stone fruit, minerality and walnut notes. The creamy palate is supported by crisp freshness and finishes bone-dry."

Explanation:
Here are five sparkling wine options to consider for your Christmas dinner, ranging in style and character.
Wine 1: This Argentinian option is "solid, a touch yeasty and dry," meaning it lacks sweetness, though the note does not mention if it is easy to drink; 'yeasty' refers to a bread-like aroma or flavor often found in sparkling wines.
Wine 2: This refined choice offers "lots of bubbly pleasure" and is made from Chardonnay and Pinot Blanc, though the note does not specify if it is sweet or dry.
Wine 3: While this is a refreshing choice, it is "softly sweet" rather than dry, and it is a 'pétillant,' which is a term for a wine that is only lightly sparkling.
Wine 4: This is a red Cabernet Sauvignon rather than a sparkling wine, so it does not fit your request, though it does feature "ample quality" and notes of cedar and tobacco.
Wine 5: This is a great fit because it is "bone-dry," meaning it has no sweetness at all, and it is made using the 'classic method,' which is a traditional process used to create bubbles in the bottle.

## Case 3

Request: "Can I get an Italian sparkling wine that tastes sweet like green apple for under 15 euros?"

The 5 wines:
Wine 1: Cave Extrême NV South Extrême Extra Brut Sparkling (Argentina). Sparkling Blend, Argentina, $8. Tasting note: "If you're looking for a pedestrian but true sparkling wine for under $10, this Chenin Blanc-based bubbly from Argentina is solid, a touch yeasty and dry. It tastes much like a Loire Valley sparkler, with baked apple, apricot and peach pit flavors. On the negative side, it's fairly foamy across the tongue and doesn't have a top-grade mouthfeel."
Wine 2: Lorenz Martini 2008 Riserva Comitissa Brut White (Alto Adige). White Blend, Italy, $25. Tasting note: "This rich sparkling wine from northern Italy offers a layered fragrance of apple, nut and just-baked bread. The palate is smooth and creamy but weightless, with delicate and crisp bubbles."
Wine 3: Monte del Frá NV Custoza Spumante Brut White (Veneto). White Blend, Italy, price unknown. Tasting note: "Here's a fresh-tasting sparkling wine from northern Italy with pretty aromas of peach, stone fruit and even a touch of melted butter. It has a sophisticated and rich side that is accented by natural sweetness and intense peach flavors."
Wine 4: Ferrari 2006 Perlé Chardonnay (Trento). Chardonnay, Italy, $35. Tasting note: "Here's a lovely sparkling wine from northern Italy, with enticing aromas of freshly baked cookies, almond and apple. The palate is creamy, with a smooth texture and elegant perlage, offering flavors of ripe apple, lemon-cream pie, vanilla and bread crust, all lifted by crisp acidity."
Wine 5: Tiamo NV Extra Dry  (Prosecco). Glera, Italy, $15. Tasting note: "Here's a luminous sparkling wine that plays up its Italian good cheer. It's a simple and straightforward expression with characteristic aromas of cut grass, stone fruit and citrus that makes for an informal but very satisfying ensemble."

Explanation:
Here is a look at these five sparkling wines to help you find a bottle that matches your preferences.
Wine 1: This wine is not from Italy, but it does feature "baked apple" flavors, though it is described as dry, which means it is not sweet.
Wine 2: This Italian wine offers a "layered fragrance of apple" and a smooth texture, but the note does not mention if it tastes sweet.
Wine 3: This Italian wine is "accented by natural sweetness" and peach flavors, though it does not specifically mention green apple.
Wine 4: This Italian wine has "flavors of ripe apple" and a creamy texture, but it is over your budget and does not mention sweetness.
Wine 5: This Italian Prosecco is within your budget, but the note does not mention green apple or sweetness, and 'Extra Dry' is a term that actually refers to a wine that is slightly sweet.

## Case 4

Request: "Can you find me a popular Australian sweet dessert wine that feels strong, heavy, and juicy for a wedding celebration, for under 15 euros?"

The 5 wines:
Wine 1: Point Ormond 2015 Sangiovese (Grampians). Sangiovese, Australia, $15. Tasting note: "This wine is spot on with the modern Aussie movement towards light-bodied, moderate-alcohol wines, with little to no oak influence. From the cool climes of Western Victoria, this is downright delicious and a total bargain. Bright, ripe red cherry, chocolate, cola and violet notes lead into a plush yet zingy palate of juicy red fruits, silky soft tannins and a long tangy finish."
Wine 2: McWilliam's Hanwood Estate 2005 Merlot (South Eastern Australia). Merlot, Australia, $12. Tasting note: "In a flight of inexpensive Australian Merlot, this wine stood out for its density and concentration. Which is not to say it's a big wine, but it does offer plenty of mixed berry fruit and hints of chocolate in a medium-bodied wine. Picks up some savory olive and coffee notes on the mouthwatering finish."
Wine 3: Ess & See 2014 Tempranillo (South Australia). Tempranillo, Australia, $28. Tasting note: "Despite the broad South Australia appellation listed on the label, this small-batch wine is from a single vineyard located between Barossa and the Adelaide Hills. It's meaty and stalky, with raisiny dark fruit, cocoa powder and Dr. Pepper notes. The palate changes directions but is equally delicious in juicy cranberry, earth and herbs, with tightly grained tannins and lively acidity."
Wine 4: Lulu B. 2009 Cabernet Sauvignon (California). Cabernet Sauvignon, US, $7. Tasting note: "Here's a wine you can serve your guests at a big party and not have to worry about price. It's dry and fruity enough to work with anything calling for a robust red wine."
Wine 5: Jean-Claude Debeaune 2011 Domaine des Nazins  (Brouilly). Gamay, France, price unknown. Tasting note: "This is a firmly structured wine with a distinct tannic character to go with austere, mineral fruits. The wine is on the sour side, making it hard to love, although some juiciness does show through at the end."

Explanation:
Here are five wines from the search results to consider for your wedding celebration.
Wine 1: This Australian wine offers a "plush yet zingy palate" of juicy red fruits, though the note does not mention if it is sweet.
Wine 2: This Australian wine provides a "density and concentration" of berry fruit, though the note does not specify if it is a sweet dessert wine.
Wine 3: This Australian wine features "raisiny dark fruit" and a juicy character, though it is over your budget and the note does not confirm it is a sweet dessert wine.
Wine 4: This wine is a "robust red wine" that is dry rather than sweet, and it is from the US rather than Australia.
Wine 5: While this wine shows "some juiciness" at the end, it is from France, is not described as sweet, and has a firm structure that may feel less heavy than you prefer.

## Case 5

Request: "Do you have a rosé from Argentina for under fifteen euros?"

The 5 wines:
Wine 1: Bodega Chacra 2007 No. 55 Pinot Noir (Río Negro Valley). Pinot Noir, Argentina, $100. Tasting note: "From vines planted in 1955, this is a rose-tinted Pinot with a woven, integrated bouquet of toast, mineral and berry fruits. There's more Burgundian character here than New World, so it pours on the cerebral scents and flavors of tea, rose hip, strawberry and raspberry. Reserved in style, but good to drink now and over the next few years. If $100 seems like a lot to spend on Argentinean Pinot, you should try to give this a taste at some point; you may be convinced otherwise."
Wine 2: Diamond Ridge Vineyards NV 2 Jakes Rosé (California). Rosé, US, $10. Tasting note: "A good deal for a dry rosé that's almost red like a light Pinot Noir. Very low in alcohol at 12.5%, it's light throughout with layers of peach and grenadine."
Wine 3: Michel Torino 2007 Rosé Malbec (Calchaquí Valley). Malbec, Argentina, $12. Tasting note: "Given the dearth of good Argentinean rosés on the market, this one from Cafayate (based on Malbec) is pretty tasty, balanced and interesting. The nose is succulent and not offputting, while the palate shows fresh red apple, cherry and length to the finish. Not complicated but racy and clean."
Wine 4: Giordano 2008 Primitivo Rosato Rosé (Puglia). Rosé, Italy, $15. Tasting note: "Here's a pale and luminous rosé from Southern Italy with a pinkish-peach color and delicate aromas of stone fruit, wild berries, white cherries and a touch of chopped mint or basil. The wine is tart but also slightly sweet in the mouth and there's a touch of bitter almond on the close."
Wine 5: Pascual Toso 2006 Magdalena Toso Limited 28 Barrels Malbec-Cabernet Sauvignon (Mendoza). Malbec-Cabernet Sauvignon, Argentina, $117. Tasting note: "Bargain hunters need not apply, but if you're looking for a pricey but serious Argentine red, the '06 Magdalena Toso is a fine place to begin. At 70% Malbec and 30% Cab, it's stout, dark and rich. Aromas of coconut and mint announce new French oak, while the density and purity of the blackberry and plum fruit is commendable. Finishes long and ripe, with spice, prune and leather. Good acidity ensures that it will age well for three to five years."

Explanation:
Here is a look at the wines you found, keeping in mind your interest in Argentine rosés under fifteen euros.
Wine 1: This wine is from Argentina, but it is a Pinot Noir rather than a rosé and exceeds your budget at $100, though it offers a "woven, integrated bouquet" of scents.
Wine 2: This is a dry rosé, meaning it is not sweet, but it is from California rather than Argentina and is described as "almost red like a" light Pinot Noir.
Wine 3: This is an Argentine rosé that fits your budget at $12, and it is described as "pretty tasty, balanced and interesting" for a beginner to try.
Wine 4: This wine is a Rosato, which is the Italian word for rosé, but it is from Italy rather than Argentina and is "tart but also slightly" sweet.
Wine 5: This is a red wine from Argentina rather than a rosé and is priced well above your budget, though it is "stout, dark and rich" in flavor.

## Case 6

Request: "I want to try a new red wine that is a little sweet and not too heavy, with some spices, and costs between 20 and 40 euros."

The 5 wines:
Wine 1: Montevina 2007 Cabernet Sauvignon (California). Cabernet Sauvignon, US, $11. Tasting note: "Harsh and sharp in tannins and acids, but this is a pretty good price for a dry, full-bodied red wine with blackberry and currant flavors. Drink with rustic fare, such as burgers or pasta with sausages."
Wine 2: Lulu B. 2009 Cabernet Sauvignon (California). Cabernet Sauvignon, US, $7. Tasting note: "Here's a wine you can serve your guests at a big party and not have to worry about price. It's dry and fruity enough to work with anything calling for a robust red wine."
Wine 3: Barrel Road 2014 Artisan Blend Red (California). Red Blend, US, $17. Tasting note: "This light- to medium-bodied red wine doesn't take itself too seriously and will be versatile with food. The fruity, almost jammy and fresh aromas lead to dry, substantive flavors and a tempting, smooth texture."
Wine 4: Gersing 2015 Pinot Noir (Eola-Amity Hills). Pinot Noir, US, $34. Tasting note: "This offers light red fruits and a dusting of spices. It's modest and balanced, with proportionate tannins and a chocolate note from aging in French oak barrels. It's a light, pleasant, but nondescript wine."
Wine 5: Terre Rouge 2011 Les Côtes de l'Ouest Syrah (California). Syrah, US, $18. Tasting note: "A remarkable wine for under $20, well made and varietally defined in cinnamon, white pepper and gamy red fruit."

Explanation:
Here are five red wine options for you to consider based on your preferences.
Wine 1: This wine is not sweet, but it is a "full-bodied red wine," meaning it feels heavy or thick in your mouth, which is the opposite of what you requested.
Wine 2: This wine is dry, meaning it is not sweet, and it is described as a "robust red wine," which is a term for a strong, heavy-bodied wine.
Wine 3: This is a "light- to medium-bodied" wine, meaning it feels lighter in your mouth, though the note does not mention sweetness or spices.
Wine 4: This wine fits your request for spices as it offers a "dusting of spices" and is light, though the note does not mention sweetness.
Wine 5: This wine features "cinnamon, white pepper" notes, which are spices, though the note does not mention if the wine is sweet.

## Case 7

Request: "I need a rosé that is not too heavy, with tropical fruit and spice flavors. Price is no object because it is a gift."

The 5 wines:
Wine 1: Buena Vista 2008 Rosé of Syrah Rosé (Carneros). Rosé, US, $22. Tasting note: "A bit heavy for a rosé, without quite the liveliness you want. It's a very fruity wine, with forward raspberry, vanilla, cocoa and spice flavors."
Wine 2: Cameron Hughes 2010 Lot 256 Rosé (Napa Valley). Rosé, US, $12. Tasting note: "Just what you want in a rosé, at a good price. It's a robust wine, dryish and spicy, with a creamy mouthfeel framing pleasant raspberry, cherry, prosciutto and vanilla flavors."
Wine 3: Saddleback 2008 Rosato di Sangiovese (Rutherford). Sangiovese, US, $23. Tasting note: "Too heavy for a rosé, with black cherry, cola and leather flavors that lack the delicacy and zest you want in a blush wine."
Wine 4: Fort Ross 2010 Fort Ross Vineyard Rosé of Pinot Noir (Sonoma Coast). Pinot Noir, US, $15. Tasting note: "This is one of the darker, fuller-bodied, richer rosés on the market. It almost has the weight of a red wine. Dry and zesty in acidity, it features powerful flavors of cherries, strawberries, cola and spices. A great wine for beef, pork and tuna. Don't drink it too cold."
Wine 5: Château Cabezac 2012 La Tradition Rosé (Minervois). Rosé, France, $11. Tasting note: "Here's a friendly, accessible and value-priced rosé that's perfect for warm-weather entertaining. Ripe cherry, plum and raspberry flood the nose and mouth, with a soft dusting of cocoa that adds interest and decadence. The ripe flavors are full and jammy, but balanced by medium acidity that keeps the palate fresh and the finish clean."

Explanation:
Here are five rosé options for your gift, each with unique characteristics to consider.
Wine 1: This wine features "forward raspberry, vanilla, cocoa and spice flavors," though the note mentions it is a bit heavy and does not specifically mention tropical fruit.
Wine 2: This is a "dryish and spicy" wine, meaning it is not sweet, though it does not mention tropical fruit flavors.
Wine 3: While this wine has spice-like notes such as cola and leather, the note says it is "too heavy for a rosé" and does not mention tropical fruit.
Wine 4: This wine offers "powerful flavors of cherries, strawberries, cola and spices," though it is a fuller-bodied wine and does not mention tropical fruit.
Wine 5: This wine has a "soft dusting of cocoa" for spice, though the note describes it as jammy and does not mention tropical fruit.

## Case 8

Request: "I am having fish for dinner and want to try a new rosé that is fresh and light, with a nice peach flavor. Can you help me find one?"

The 5 wines:
Wine 1: Bieler Père et Fils 2009 Rosé (Coteaux d'Aix-en-Provence). Rosé, France, $11. Tasting note: "This fresh and flavorful rosé is as easy to like as its gentle price tag. There's loads of youthful strawberry and peach fruit, propped up by a bright line of acidity that carries the flavors through to a medium finish. Pick this for your next warm weather gathering."
Wine 2: Stepping Stone by Cornerstone 2012 Corallina Rosé of Syrah Rosé (Napa Valley). Rosé, US, $20. Tasting note: "An easy, fun rosé, with apricot, peach, orange and melon flavors, brightened with crisp acidity. The finish is nice and dry."
Wine 3: Le P'tit Paysan 2011 Pierre's Pirouette Rosé of Mourvèdre (San Benito County). Mourvèdre, US, $18. Tasting note: "A lovely rosé, dry and crisp, with peach skin, orange, strawberry and white pepper flavors, highlighted by brisk acidity. Would score higher if not for a certain heaviness."
Wine 4: Fratta Pasini 2007 Chiaretto Rosé (Bardolino). Rosé, Italy, price unknown. Tasting note: "Here's a bright rosé with a pretty peach color and mature aromas of berry and stone fruit. It has a flat but smooth mouthfeel with some notes of bitter almond on the close."
Wine 5: Stemmari 2016 Rosato (Terre Siciliane). Rosato, Italy, $10. Tasting note: "Here's a fun everyday rosé that offers delicate raspberry and citrus flavors alongside fresh acidity. It's simple but well made, with a clean finish."

Explanation:
Here are five rosé options to consider for your fish dinner, each offering a unique profile.
Wine 1: This wine features "loads of youthful strawberry and peach" fruit, which matches your request for a fresh and light peach flavor.
Wine 2: This option offers "apricot, peach, orange and melon" flavors and is described as dry, meaning it has no noticeable sugar.
Wine 3: You will find "peach skin, orange, strawberry" flavors here, though the note mentions a certain heaviness, which refers to the wine feeling thicker or more substantial on the palate.
Wine 4: This wine has a "pretty peach color" and stone fruit aromas, though the note does not mention if it is light or fresh.
Wine 5: While this wine is well made with "delicate raspberry and citrus" flavors, the note does not mention the peach flavor you are looking for.

## Case 9

Request: "Can you recommend a really popular sweet American dessert wine that costs between 20 and 40 euros? I am looking for something light with cherry and spice flavors and a creamy feel that everyone likes."

The 5 wines:
Wine 1: Barton & Guestier 2009 Reserve Cabernet Sauvignon (Vin de Pays d'Oc). Cabernet Sauvignon, France, $8. Tasting note: "This wine is quite the bargain, offering nice fruit and spice for under $10. Simply structured with soft tannins, juicy black currant and plum flavors all accented by a hint of pepper. Drink now."
Wine 2: Carol Shelton NV Black Magic Late Harvest Zinfandel (Sonoma County). Zinfandel, US, $20. Tasting note: "Other than being very sweet, this dessert wine has little to recommend it. It's soft and rich in white sugar flavors, with traces of oranges, red currants, chocolate and anise. High alcohol gives it a peppery burn."
Wine 3: Kilikanoon 2014 Killerman's Run Cabernet Sauvignon (Clare Valley). Cabernet Sauvignon, Australia, $20. Tasting note: "For $20, you could do a lot worse than to sample this wine, which boasts plenty of varietal character and ample quality. Cedar, tobacco, cassis and dark chocolate suggest a fully ripe wine, while the the structure remains fine and linear, with gentle, cocoa-powder-textured tannins that line the finish. Drink now–2025."
Wine 4: Clos Solène 2010 Sweet Clémentine Grenache (Paso Robles). Grenache, US, $65. Tasting note: "Sweet with raspberry jam, cherry liqueur and vanilla cream flavors, this is a good dessert wine. But it could be a lot better if it were more intense. The finish trails off a little."
Wine 5: Salvatore Molettieri 2003 Riserva Vigna Cinque Querce  (Taurasi). Aglianico, Italy, $94. Tasting note: "Here's a modern and beautiful wine with warming tones of vanilla, spice, chocolate and blackberry. The wine is thick and dense with dark extraction and very solid tannins. Drink after 2010. A Marc de Grazia selection, various American importers."

Explanation:
Here are five wines to consider based on your interest in exploring different styles.
Wine 1: This wine is not a dessert wine, but it offers "nice fruit and spice" and soft tannins, which are the textures that make a wine feel smooth and less harsh on the tongue.
Wine 2: This is a sweet American dessert wine that features "traces of oranges, red currants" and anise, though it lacks the specific cherry flavor you requested.
Wine 3: This is not a dessert wine, but it provides a creamy feel through "gentle, cocoa-powder-textured tannins," which refers to the drying sensation in the mouth caused by natural compounds in grape skins.
Wine 4: This American dessert wine fits your request well with its "cherry liqueur and vanilla cream" flavors, though it is priced above your 40 euro budget.
Wine 5: This is not a dessert wine and exceeds your budget, but it does feature "warming tones of vanilla, spice" and a thick, dense body.

## Case 10

Request: "Can you help me find a really popular, sweet dessert wine that is strong, heavy, and super smooth, with peach and honey flavors?"

The 5 wines:
Wine 1: Domaine des Baumard 2009 Carte d'Or Chenin Blanc (Coteaux du Layon). Chenin Blanc, France, price unknown. Tasting note: "A wine that contrasts extreme sweetness with freshness. It has beautiful acidity as well as a great swathe of sweet peach and orange laced with honeyed cream."
Wine 2: Longboard 2010 Late Harvest Sémillon (North Coast). Sémillon, US, $48. Tasting note: "A very good dessert wine, whose acidity provides balance to the sweet apricot, orange, vanilla and honeysuckle flavors. A bit of tease, it would score far higher with greater intensity."
Wine 3: Kenefick Ranch 2012 Pickett Road White (Calistoga). Rhône-style White Blend, US, $24. Tasting note: "This is an easy-drinking wine, with ripe, forward citrus, peach and tropical fruit flavors. There's just enough acidity to balance the sweetness. The blend is Marsanne, Grenache Blanc and Viognier."
Wine 4: Château Rabaud-Promis 2006  Sauternes. Bordeaux-style White Blend, France, price unknown. Tasting note: "A wine that has taken the fruity route, with peach, sweet apple and honey flavors dominating. It is ripe and lush, although not hugely concentrated. It is already ready to drink, easy and friendly."
Wine 5: Cambria 2006 Tepusquet Vineyard Late Harvest Viognier (Santa Maria Valley). Viognier, US, $16. Tasting note: "With the massive honeyed sweetness, this dessert wine is easy to enjoy, but it has more going for it than just that. There are also polished apricot, pineapple brûlée and vanilla custard flavors."

Explanation:
Here are five dessert wines that feature the sweet, fruity profiles you are looking for.
Wine 1: This wine is a great choice because it features a "great swathe of sweet peach" and honeyed cream, though it also includes acidity, which is the tartness that keeps a wine from tasting too sugary.
Wine 2: This selection offers lovely apricot and honeysuckle flavors, though it does not explicitly mention the heavy or strong qualities you requested.
Wine 3: This easy-drinking blend provides "ripe, forward citrus, peach" flavors, though it does not specifically mention honey notes.
Wine 4: This wine is a friendly option where "peach, sweet apple and honey" flavors dominate, and it is described as lush, which refers to a rich and velvety texture.
Wine 5: This wine fits your request well with its "massive honeyed sweetness" and polished apricot flavors, providing a smooth experience.

## Case 11

Request: "I want to try a new kind of sweet wine that is strong and heavy with dark berry flavors, feels fresh, and costs between twenty and forty euros."

The 5 wines:
Wine 1: Unti 2008 Barbera (Dry Creek Valley). Barbera, US, $26. Tasting note: "This is a tough, dry wine that needs rich fare to balance it out. It's very tannic and sharp in acidity, with flavors of coffee, blackberries, dark unsweetened chocolate and spices. Should develop well for many years, gradually mellowing and sweetening."
Wine 2: Bogle 2009 Petite Sirah (California). Petite Sirah, US, $11. Tasting note: "With sweet berry, cherry and spice flavors, this is a fine wine for drinking now with everyday fare. It's soft and a little sweet, with bracing tannins."
Wine 3: Conde de Siruela 2004 Crianza  (Ribera del Duero). Tempranillo, Spain, $21. Tasting note: "More sharp and jumpy than many over-$20 wines from the region, but if you like a more racy, acidic style it may be up your alley. The wine offers blackberry flavors, spice and some herbal notes, while the finish thickens with mushroom and chocolate. A good but sketchy wine with a few loose ends."
Wine 4: Guenoc 2014 Pinot Noir (California). Pinot Noir, US, $12. Tasting note: "This straightforward, affordable dry wine is good and fruity, with medium body, moderate tannins and plenty of red cherry and blackberry flavors."
Wine 5: Kilikanoon 2014 Killerman's Run Cabernet Sauvignon (Clare Valley). Cabernet Sauvignon, Australia, $20. Tasting note: "For $20, you could do a lot worse than to sample this wine, which boasts plenty of varietal character and ample quality. Cedar, tobacco, cassis and dark chocolate suggest a fully ripe wine, while the the structure remains fine and linear, with gentle, cocoa-powder-textured tannins that line the finish. Drink now–2025."

Explanation:
Here are five wines that feature dark berry flavors and fall within your specified price range.
Wine 1: This wine offers "flavors of coffee, blackberries" and dark chocolate, though it is currently a dry wine rather than sweet.
Wine 2: This selection is "soft and a little sweet" with berry flavors, though it is priced below your requested range.
Wine 3: You will find "blackberry flavors, spice and" herbal notes in this wine, though the note does not mention sweetness.
Wine 4: This wine features "plenty of red cherry and" blackberry flavors, though it is a dry wine and priced below your range.
Wine 5: This wine has a ripe character with notes of cassis and dark chocolate, though the note does not mention sweetness and it is a dry wine with "gentle, cocoa-powder-textured tannins," which are the compounds that provide a drying sensation in the mouth.

## Case 12

Request: "Hi, I need a nice white wine as a gift, something really sweet and light that tastes super juicy. Price doesn't matter at all."

The 5 wines:
Wine 1: Delaney Blue Vineyards 2014 Sauvignon Blanc (Napa Valley). Sauvignon Blanc, US, $15. Tasting note: "This is an innocuous, flowery and lemony white wine priced to sell that offers a creamy texture amid a light body and soul. For picnics and larger gatherings, it'll represent well."
Wine 2: McManis 2010 Pinot Grigio (California). Pinot Grigio, US, $10. Tasting note: "This is a sweet, softly simple wine whose apricot, citrus and peach flavors will satisfy those looking for a decent everyday white wine."
Wine 3: Red Pony Ranch 2009 Pinot Gris (Santa Barbara County). Pinot Gris, US, $12. Tasting note: "Good price for a white wine this classy. At first it tastes a little sweet, with jammy apricot and pineapple fruit flavors, but the acidity is so good, it leaves behind a clean, dry aftertaste."
Wine 4: La Folia Winery 2013 Fiano (Sierra Foothills). Fiano, US, $26. Tasting note: "This is an interesting, dry white wine from an unusual grape variety. It's more savory than fruity, as the aromas resemble white and black pepper, while flavors are subtle and figgy. The texture is quite rich and the finish lingers nicely. It's very full-bodied for a white, and definitely worth a try."
Wine 5: Materra Cunat Family Vineyards 2012 Estate Grown Sauvignon Blanc (Oak Knoll District). Sauvignon Blanc, US, $18. Tasting note: "This is a savory wine whose price makes it a decent value. It's crisp in acidity, with off-dry lemon, lime, tangerine and honey flavors. Easy to drink with almost anything that calls for a slightly sweet white wine."

Explanation:
Here are five white wine options to consider for your gift, each with its own unique flavor profile.
Wine 1: This wine offers a "creamy texture amid a light body" that is easy to drink, though the note does not mention if it is sweet.
Wine 2: This is a "sweet, softly simple wine" with juicy fruit flavors like apricot and peach that fit your request perfectly.
Wine 3: It "tastes a little sweet" with juicy pineapple flavors, though it has a dry finish, meaning it lacks the sugary sensation that lingers on the tongue.
Wine 4: This wine is described as a "dry white wine," which means it is the opposite of sweet, and it focuses on savory pepper and fig flavors rather than being juicy.
Wine 5: This is an "off-dry lemon, lime" wine, meaning it has just a touch of sweetness, and it is described as easy to drink.

## Case 13

Request: "Can you show me a cheap, bone-dry sparkling wine that tastes like peach and is something totally weird I've never heard of?"

The 5 wines:
Wine 1: Cave Extrême NV South Extrême Extra Brut Sparkling (Argentina). Sparkling Blend, Argentina, $8. Tasting note: "If you're looking for a pedestrian but true sparkling wine for under $10, this Chenin Blanc-based bubbly from Argentina is solid, a touch yeasty and dry. It tastes much like a Loire Valley sparkler, with baked apple, apricot and peach pit flavors. On the negative side, it's fairly foamy across the tongue and doesn't have a top-grade mouthfeel."
Wine 2: Cuckoo's Nest 2014 Aromatique Viognier-Gewürztraminer (Oregon). Viognier-Gewürztraminer, US, $15. Tasting note: "Off dry and fruity, this simple wine tastes like peach juice, with a bit of citrus. It's pleasant but one-dimensional."
Wine 3: Terre di San Venanzio Fortunato NV Extra Dry  (Prosecco di Valdobbiadene). Prosecco, Italy, $20. Tasting note: "This is a fresh but immediately informal sparkling wine with drying mineral notes backed by peach, citrus and chopped herbs. It's low-impact and compact in the mouth but does offer a pristine, polished finish."
Wine 4: Browne Family Vineyards 2016 Grenache Rosé (Columbia Valley (WA)). Rosé, US, $17. Tasting note: "This wine is a very pale peach color. Aromas of strawberry candy, watermelon and citrus peel lead to light dry-fruit flavors. The concentration seems a bit lacking."
Wine 5: Monte del Frá NV Custoza Spumante Brut White (Veneto). White Blend, Italy, price unknown. Tasting note: "Here's a fresh-tasting sparkling wine from northern Italy with pretty aromas of peach, stone fruit and even a touch of melted butter. It has a sophisticated and rich side that is accented by natural sweetness and intense peach flavors."

Explanation:
Here are five sparkling wine options that explore different expressions of peach flavors and unique styles.
Wine 1: This Argentinian sparkler is bone-dry and features "apricot and peach pit flavors" in a style that is quite unusual for most beginners.
Wine 2: While this wine is definitely weird and "tastes like peach juice," it is off-dry rather than bone-dry, meaning it has a noticeable hint of sugar.
Wine 3: This Prosecco is a unique find that offers "drying mineral notes backed by peach," which refers to the chalky or stony sensation on the palate that makes a wine feel dry.
Wine 4: This rosé is a very interesting choice, though the note mentions it has "light dry-fruit flavors" rather than the specific peach taste you requested.
Wine 5: This Italian sparkling wine is a rare find that features "intense peach flavors," though the note mentions it has a touch of natural sweetness rather than being bone-dry.

## Case 14

Request: "Can I get a red wine that tastes like coffee and mushrooms to drink on this hot summer afternoon?"

The 5 wines:
Wine 1: Union de Vignerons de l'Île de Beauté 2016 Terra Santa Rosé (Ile de Beauté). Rosé, France, $10. Tasting note: "This light, fruity wine is a perfect summer apéritif. With a crisp texture and attractive red fruit, it's lively and refreshing. Drink now."
Wine 2: Château Pas du Cerf 2013 Rosé (Côtes de Provence). Rosé, France, $15. Tasting note: "Crisp and fruity, this wine demands to be drunk this summer. With bright red fruits, a light smoky texture and lime zest flavor, it is light, fresh and fragrant at the end."
Wine 3: Bougrier 2016  Muscadet. Melon, France, $11. Tasting note: "This is a simple fruity wine that is just right for the summer. Light citrus and orange-zest flavors give the wine its lift and brightness. Drink now."
Wine 4: Moura Basto 2013 Tinto Red (Tejo). Portuguese Red, Portugal, price unknown. Tasting note: "A ripe and fruity wine, it is full of bright red fruits, very soft tannins and juicy acidity. It's just the wine for drinking young, so drink this summer through 2015."
Wine 5: Les Vignobles Gueissard 2016 Les Papilles Rosé (Côtes de Provence). Rosé, France, $15. Tasting note: "This is a delicious and fruity wine with attractive acidity and bright, ebullient character—it's just waiting for summer. The up-front red fruits and acidity are well in balance. This is ready to drink."

Explanation:
While none of these wines feature the coffee or mushroom notes you requested, they are all excellent choices for a hot summer afternoon.
Wine 1: This wine does not have coffee or mushroom flavors, but it is a "perfect summer apéritif," which is a drink served before a meal to stimulate the appetite.
Wine 2: This wine lacks coffee or mushroom notes, but it "demands to be drunk" this summer because it is light and refreshing.
Wine 3: This wine does not taste like coffee or mushrooms, but it is "just right for the summer" because of its bright citrus flavors.
Wine 4: This red wine does not have coffee or mushroom notes, but it features "very soft tannins," which are the compounds that provide a drying sensation in the mouth.
Wine 5: This wine does not offer coffee or mushroom flavors, but it has an "ebullient character," meaning it is cheerful and full of energy for a summer day.

## Case 15

Request: "Hi, I am looking for a new sparkling wine that feels crisp to go with a cheese board, and I want to spend between 20 and 40 euros."

The 5 wines:
Wine 1: Kilikanoon 2014 Killerman's Run Cabernet Sauvignon (Clare Valley). Cabernet Sauvignon, Australia, $20. Tasting note: "For $20, you could do a lot worse than to sample this wine, which boasts plenty of varietal character and ample quality. Cedar, tobacco, cassis and dark chocolate suggest a fully ripe wine, while the the structure remains fine and linear, with gentle, cocoa-powder-textured tannins that line the finish. Drink now–2025."
Wine 2: Cave Extrême NV South Extrême Extra Brut Sparkling (Argentina). Sparkling Blend, Argentina, $8. Tasting note: "If you're looking for a pedestrian but true sparkling wine for under $10, this Chenin Blanc-based bubbly from Argentina is solid, a touch yeasty and dry. It tastes much like a Loire Valley sparkler, with baked apple, apricot and peach pit flavors. On the negative side, it's fairly foamy across the tongue and doesn't have a top-grade mouthfeel."
Wine 3: Laetitia 2008 Brut de Blancs Sparkling (Arroyo Grande Valley). Sparkling Blend, US, $28. Tasting note: "Good price for a sparkling wine this delicious and refined. Offers lots of bubbly pleasure, with orange, lime, vanilla, honey and yeasty flavors. Made from Chardonnay and Pinot Blanc."
Wine 4: Sonoma Coast Vineyards 2007 Sparkling (Sonoma Coast). Sparkling Blend, US, $25. Tasting note: "Excellent price for a coastal sparkling wine made from the superior grape varieties of Pinot Noir and Chardonnay. Rich and ripe in strawberries, limes and vanilla, it has a doughy yeastiness, with crisp acidity and a dry finish."
Wine 5: Korbel NV Chardonnay  (California). Champagne Blend, US, $12. Tasting note: "Good price for a sparkling wine of this quality. It's smooth and creamy, with layers of Mandarin orange, peach, vanilla and smoky yeast that finish with a honeyed richness."

Explanation:
Here are five sparkling wine options for your cheese board, ranging in style and price.
Wine 1: This is a red wine rather than a sparkling wine, so it does not meet your request for a crisp bubbly, though it does feature "fine and linear" structure, which refers to the wine's focused and straight-forward mouthfeel.
Wine 2: This is a very affordable option that is "solid, a touch yeasty"—meaning it has aromas or flavors reminiscent of bread dough—though the note does not specifically describe it as crisp.
Wine 3: This sparkling wine falls within your budget and offers "bubbly pleasure" with bright citrus notes that should pair well with cheese.
Wine 4: This wine fits your budget and provides a "crisp acidity"—a term for the refreshing, tart sensation that makes a wine feel lively—along with a dry finish that is excellent for cheese.
Wine 5: This is a budget-friendly sparkling wine that is "smooth and creamy" in texture, though the note does not mention if it is crisp.

## Case 16

Request: "I'm looking for a sweet dessert wine from a small maker that tastes like dark berries, feels really fresh, and packs a strong punch for a quiet night in."

The 5 wines:
Wine 1: Wines & Winemakers 2012 Companhia das Lezírias Catapereiro Tinto Red (Tejo). Portuguese Red, Portugal, $12. Tasting note: "A smooth and rich wine that is already delicious. It has ripe berry fruits, soft tannins and a full, juicy feel. A streak of acidity cuts through this generous wine. Drink now."
Wine 2: Casa de Vila Verde 2014 Pluma Rosé (Vinho Verde). Rosé, Portugal, price unknown. Tasting note: "Here is a lightly sweet, fresh wine that has crisp red-currant and raspberry flavors. It's bright, clean and ready to drink now."
Wine 3: Château Julien 2005 Private Reserve Syrah (Monterey County). Syrah, US, $36. Tasting note: "If you're looking for a soft, sweetish wine, here's one. It has flavors of ripe red and black cherries, currants, dark chocolate, root beer and licorice, and tastes like a fruit and honey energy bar."
Wine 4: Carol Shelton NV Black Magic Late Harvest Zinfandel (Sonoma County). Zinfandel, US, $20. Tasting note: "Other than being very sweet, this dessert wine has little to recommend it. It's soft and rich in white sugar flavors, with traces of oranges, red currants, chocolate and anise. High alcohol gives it a peppery burn."
Wine 5: Cameron Hughes 2010 Lot 357 Meritage (Napa Valley). Meritage, US, $18. Tasting note: "Here's a rich, smooth wine for drinking now. It's softly luscious, packed with blackberry, cherry, anise and cedar flavors that finish with quite a bit of complexity."

Explanation:
Here are five wines that offer a variety of flavors and styles to explore for your quiet night in.
Wine 1: This wine features "ripe berry fruits" and a juicy feel, though it does not mention being sweet.
Wine 2: This is a "lightly sweet, fresh wine" with bright berry flavors, though it does not mention a strong punch of alcohol.
Wine 3: This "soft, sweetish wine" offers dark fruit flavors like cherries and currants, though it does not mention a high alcohol content.
Wine 4: This dessert wine is "very sweet" and packs a strong punch due to its high alcohol, which is the concentration of ethanol that gives the wine its strength.
Wine 5: This wine is "packed with blackberry, cherry" flavors and has a rich, smooth feel, though it does not mention being sweet.

## Case 17

Request: "I need a nice sweet wine for a spicy curry, light and tasting of honey and nuts. Price doesn't matter because it's a present."

The 5 wines:
Wine 1: Bridlewood 2000 Sauvignon Blanc (Santa Ynez Valley). Sauvignon Blanc, US, $12. Tasting note: "A lovely wine, made even more attractive by the value price. It has flavors and lemons and limes and a ripe, sweet edge of honey, although it's technically dry. The acidity is clean and refreshing."
Wine 2: Lucien Albrecht 2012 Réserve Gewurztraminer (Alsace). Gewürztraminer, France, $22. Tasting note: "Moving towards medium-sweet, this is a honeyed, spicy wine, ripe and full of fruits. An easy, entry-level wine, it's deliciously rich and ready to drink."
Wine 3: Wunsch & Mann 2012 Pfersigberg Grand Cru Pinot Gris (Alsace). Pinot Gris, France, $34. Tasting note: "Well on the way to sweet, this soft, spicy wine has light acidity and a gentle feel, with just a tangy, mineral edge to suggest some potential. Drink now."
Wine 4: Coastal Ridge 2010 Riesling (California). Riesling, US, $9. Tasting note: "If you like your white wines fruity and sweet, this one's for you. It has pretty flavors of peaches, honey and spices."
Wine 5: Domaine des Baumard 2009 Carte d'Or Chenin Blanc (Coteaux du Layon). Chenin Blanc, France, price unknown. Tasting note: "A wine that contrasts extreme sweetness with freshness. It has beautiful acidity as well as a great swathe of sweet peach and orange laced with honeyed cream."

Explanation:
Here are five wines that offer a variety of sweet and spicy profiles to pair with your curry.
Wine 1: This wine features a "ripe, sweet edge of honey" and citrus notes, though it is technically dry, which means it has no residual sugar.
Wine 2: This is a "honeyed, spicy wine" that is medium-sweet, meaning it has a noticeable level of sugar that balances well with spice.
Wine 3: This "soft, spicy wine" is well on its way to being sweet, though the note does not specifically mention honey or nut flavors.
Wine 4: If you enjoy fruity wines, this selection offers "pretty flavors of peaches, honey" and spices to complement your meal.
Wine 5: This wine provides a "great swathe of sweet" flavors like peach and honeyed cream, though it does not mention nut flavors.

## Case 18

Request: "Can I get a rosé that isn't too heavy and tastes like green apple?"

The 5 wines:
Wine 1: Casa do Valle 2014 Rosé (Vinho Verde). Rosé, Portugal, $13. Tasting note: "This is hardly a fashionable color for rosé, deep and almost like a light red wine. It tastes heavy, although the red fruits are cut by ample acidity. The finish is rich and ripe."
Wine 2: River Road 2012 Rosé of Pinot Noir Rosé (Russian River Valley). Rosé, US, $15. Tasting note: "Dark and heavy for a rosé, with extracted strawberry, red apple and spice flavors that finish a little sweet. Yet there's something deliciously  sippable about it."
Wine 3: Buena Vista 2008 Rosé of Syrah Rosé (Carneros). Rosé, US, $22. Tasting note: "A bit heavy for a rosé, without quite the liveliness you want. It's a very fruity wine, with forward raspberry, vanilla, cocoa and spice flavors."
Wine 4: Castello di Amorosa 2011 Gioia Rosato d' Sangiovese (California). Sangiovese, US, $24. Tasting note: "A little dark and heavy for a rosé, with jammy flavors of raspberries, vanilla and brown sugar. It sure is tasty, however, especially with prosciutto, melons and figs."
Wine 5: Château de Roquefort 2011 Corail Rosé (Côtes de Provence). Rosé, France, $20. Tasting note: "Wonderfully fruity, this is a clean, crisp and food-friendly rosé. It poised and elegant, with a ripe fruit character that's balanced by taut acidity and lime zest flavor."

Explanation:
Here is a selection of rosés to consider as you explore your preferences.
Wine 1: While this wine is not light, the "red fruits are cut" by acidity, which is the sharp, refreshing sensation that can sometimes mimic the tartness of a green apple.
Wine 2: This wine is not light and does not feature green apple, but it does have "extracted strawberry, red apple" flavors, which refers to the concentrated taste of the fruit.
Wine 3: This wine is not light and does not mention green apple, but it is "a very fruity wine" with forward notes of raspberry and spice.
Wine 4: This wine is not light and does not taste like green apple, but it offers "jammy flavors of raspberries," meaning it has a thick, concentrated fruit character.
Wine 5: This wine is crisp and elegant, and while it does not mention green apple, it features "lime zest flavor," which provides a bright, citrusy acidity similar to the tartness you are looking for.

## Case 19

Request: "Hi, I am looking for a sweet dessert wine that tastes like honey and nuts, and I want to spend between 20 and 40 euros."

The 5 wines:
Wine 1: Optima 2006 Orgaz Zinfandel Port (Dry Creek Valley). Port, US, $26. Tasting note: "Everything's nice about this dessert wine except for the thinness of flavor. It's honey-sweet, with firm tannins and a bracing jolt of warming alcohol, with sweet caramelization from wood. But the fruit is dilute. Needs greater concentration."
Wine 2: Bonterra 2009 Bartolucci Vineyard Muscat (Lake County). Muscat, US, $16. Tasting note: "Good price for a zesty, sweet dessert wine. It's a nice way to finish dinner over something with white and yellow fruit, vanilla and custard ingredients. Shows rich, honeyed orange, apricot and honey flavors, with tingly acidity."
Wine 3: Stephen & Walker 2009 Patrona Muscat Canelli (Alexander Valley). Muscat Canelli, US, $38. Tasting note: "This dessert wine is very sweet but not incredibly so, with a flavor like apricot and tangerine jam, drizzled with honey and vanilla extract and sprinkled with cinnamon. If that sounds delicious, it is, and the acidity makes it clean and zesty. The price isn't bad, considering that this is a full bottle, not a half bottle as so many dessert wines are."
Wine 4: Fort Ross 2012 Late Harvest Chardonnay (Fort Ross-Seaview). Chardonnay, US, $45. Tasting note: "Honey, tangerine, apricot and vanilla flavors characterize this dessert wine. With a residual sugar of 97 g/L, it's intensely sweet, but balanced with crisp acidity."
Wine 5: Bridlewood 2000 Sauvignon Blanc (Santa Ynez Valley). Sauvignon Blanc, US, $12. Tasting note: "A lovely wine, made even more attractive by the value price. It has flavors and lemons and limes and a ripe, sweet edge of honey, although it's technically dry. The acidity is clean and refreshing."

Explanation:
Here are five dessert wines that feature honey notes and fall within or near your specified price range.
Wine 1: This wine fits your request because it is "honey-sweet, with firm tannins" and warming alcohol, though it lacks the nuttiness you mentioned.
Wine 2: This option offers "rich, honeyed orange, apricot" flavors, though it does not mention nuttiness and is priced slightly below your budget.
Wine 3: This wine is "drizzled with honey and vanilla" and fits your budget, though it does not specifically mention nut flavors.
Wine 4: This wine features "honey, tangerine, apricot and vanilla" flavors, though it does not mention nuts and exceeds your budget.
Wine 5: This wine has a "ripe, sweet edge of honey" and is technically dry, which means it lacks the high sugar content typically found in dessert wines.

## Case 20

Request: "I need a white wine that tastes like lemon with a creamy feel, and it should be a little sweet and very light. Money is no object because it is a present."

The 5 wines:
Wine 1: McManis 2010 Pinot Grigio (California). Pinot Grigio, US, $10. Tasting note: "This is a sweet, softly simple wine whose apricot, citrus and peach flavors will satisfy those looking for a decent everyday white wine."
Wine 2: Delaney Blue Vineyards 2014 Sauvignon Blanc (Napa Valley). Sauvignon Blanc, US, $15. Tasting note: "This is an innocuous, flowery and lemony white wine priced to sell that offers a creamy texture amid a light body and soul. For picnics and larger gatherings, it'll represent well."
Wine 3: La Folia Winery 2013 Fiano (Sierra Foothills). Fiano, US, $26. Tasting note: "This is an interesting, dry white wine from an unusual grape variety. It's more savory than fruity, as the aromas resemble white and black pepper, while flavors are subtle and figgy. The texture is quite rich and the finish lingers nicely. It's very full-bodied for a white, and definitely worth a try."
Wine 4: Materra Cunat Family Vineyards 2012 Estate Grown Sauvignon Blanc (Oak Knoll District). Sauvignon Blanc, US, $18. Tasting note: "This is a savory wine whose price makes it a decent value. It's crisp in acidity, with off-dry lemon, lime, tangerine and honey flavors. Easy to drink with almost anything that calls for a slightly sweet white wine."
Wine 5: Concannon 2010 Selected Vineyards Pinot Grigio (Central Coast). Pinot Grigio, US, $10. Tasting note: "Drink this dryish wine with almost anything that calls for a light-bodied, crisp white, and don't worry about it. It has savory citrus flavors, with a pleasant hint of vanilla honey."

Explanation:
Here are five white wine options for your gift, each with unique characteristics to consider.
Wine 1: This wine features "citrus and peach flavors" and is sweet, though it does not mention a creamy texture.
Wine 2: This choice offers a "creamy texture amid a" light body and lemony flavors, though it does not explicitly mention sweetness.
Wine 3: While this wine has a rich texture, it is dry rather than sweet and is full-bodied, which means it feels "very full-bodied for a" white wine rather than light.
Wine 4: This wine provides "off-dry lemon, lime" flavors, meaning it is slightly sweet, though it does not mention a creamy texture.
Wine 5: This light-bodied wine has "savory citrus flavors" and a hint of honey, though it is described as dryish rather than sweet and does not mention a creamy texture.

## Case 21

Request: "Can you show me a weird Italian bubbly under 15 euros that tastes nutty and feels super smooth? I want to try something totally new that I've never heard of."

The 5 wines:
Wine 1: Mumm Napa NV Brut Prestige Sparkling (Napa Valley). Sparkling Blend, US, $22. Tasting note: "This is a very good, everyday bubbly. It's dryish and crisp, with honey, orange, strawberry and leesy flavors. The mouthfeel is a little rough. Made from Chardonnay, Pinot Noir, Pinot Gris and Pinot Meunier."
Wine 2: Chandon 2007 Vintage Brut Sparkling (Yountville). Sparkling Blend, US, $45. Tasting note: "Rich and smooth, this has complex flavors of raspberry, almond biscotti, lime and vanilla, with a smoky note. The texture shows real finesse. Made from Pinot Noir and Chardonnay, it's a first class bubbly."
Wine 3: Korbel NV Blanc de Noirs Sparkling (California). Sparkling Blend, US, $14. Tasting note: "A little sweet, a little scoury, but at this price,a good bargain. It's a refreshingly clean, crisp bubbly with raspberry, lime and sourdough flavors. The blend is Pinot Noir, Gamay, Sangiovese and Zinfandel."
Wine 4: Korbel 2009 Made with Organically Grown Grapes Brut Sparkling (California). Sparkling Blend, US, $16. Tasting note: "A sweetly delicious bubbly, with fine bubbles and a rich yeastiness to the citrus, cherry and vanilla flavors. The blend is of French Colombard, Chardonnay and Sangiovese."
Wine 5: Gloria Ferrer NV Blanc de Noirs Sparkling (Carneros). Sparkling Blend, US, $22. Tasting note: "A rich, fruity bubbly for drinking now. It's a little coarse and scoury, but delicious, with candied lime, strawberry and vanilla flavors."

Explanation:
Here are five sparkling wines to consider for your next tasting experience.
Wine 1: This wine is not Italian, but it offers "leesy flavors," which refers to the nutty, bread-like taste that comes from the yeast cells left in the bottle.
Wine 2: While not Italian, this selection is "rich and smooth" and features almond notes, though it exceeds your budget.
Wine 3: This American wine is under 15 euros and features "sourdough flavors," which provides a nutty profile, though the note does not mention if it feels smooth.
Wine 4: This is not an Italian wine, but it does have a "rich yeastiness" that provides a nutty quality, though the note does not describe the texture as smooth.
Wine 5: This wine is not Italian and the note does not mention nutty flavors or a smooth texture, describing it instead as "a little coarse" or rough on the palate.

## Case 22

Request: "My partner and I are having a romantic dinner tonight and I am looking for a light, sweet dessert wine that tastes like coffee and vanilla."

The 5 wines:
Wine 1: Clos Solène 2010 Sweet Clémentine Grenache (Paso Robles). Grenache, US, $65. Tasting note: "Sweet with raspberry jam, cherry liqueur and vanilla cream flavors, this is a good dessert wine. But it could be a lot better if it were more intense. The finish trails off a little."
Wine 2: Carol Shelton NV Black Magic Late Harvest Zinfandel (Sonoma County). Zinfandel, US, $20. Tasting note: "Other than being very sweet, this dessert wine has little to recommend it. It's soft and rich in white sugar flavors, with traces of oranges, red currants, chocolate and anise. High alcohol gives it a peppery burn."
Wine 3: Longboard 2010 Late Harvest Sémillon (North Coast). Sémillon, US, $48. Tasting note: "A very good dessert wine, whose acidity provides balance to the sweet apricot, orange, vanilla and honeysuckle flavors. A bit of tease, it would score far higher with greater intensity."
Wine 4: Rare NV 4 Grape Blend White (California). White Blend, US, $10. Tasting note: "This seems so sweet, you could almost classify it as a dessert wine. It has simple orange, pineapple and vanilla flavors."
Wine 5: Isole e Olena 2012  Chianti Classico. Red Blend, Italy, $29. Tasting note: "Here's a structured but elegant wine that opens with aromas of wild berry, mint, clove and a balsamic note. The firm, fresh palate offers dried black cherry, raspberry, menthol, white pepper, grilled herb and a note of well-integrated oak while velvety tannins provide support. It's great now but it will be even better in a few years. Drink through 2020."

Explanation:
Here are five wines to consider for your romantic dinner, though please note that none of these options specifically feature a coffee flavor profile.
Wine 1: This wine is sweet and features "vanilla cream flavors," which matches your request for a dessert wine with vanilla notes.
Wine 2: This is a very sweet wine that includes "traces of... chocolate," though it does not mention vanilla or coffee.
Wine 3: This wine offers a balance of sweetness and acidity—the sharpness that makes a wine taste crisp rather than flabby—and includes "vanilla and honeysuckle flavors."
Wine 4: This is a very sweet option that provides "simple orange, pineapple and vanilla flavors" for your dessert course.
Wine 5: This is a structured, elegant red blend, but it does not contain the sweetness, coffee, or vanilla flavors you are looking for.

## Case 23

Request: "Hi, I would love to try a new red wine today that tastes like spices and chocolate."

The 5 wines:
Wine 1: BOND 2005 Melbury Red (Napa Valley). Bordeaux-style Red Blend, US, $275. Tasting note: "Lots of fresh herbs and spices in this beautiful red wine. Offers loads of red and black currants and chocolate, with a fine application of cedar and cigar box from oak. Very fine, enormously likeable. Drink now through 2015."
Wine 2: Swiftwater Cellars 2012 Zephyr Ridge Merlot (Horse Heaven Hills). Merlot, US, $35. Tasting note: "This outright delicious wine brings aromas of herbs, coffee and pencil lead along with a mixture of red and blue fruit. The flavors are sweet, luscious and concentrated, bringing a very high yum factor. Give it plenty of time to open up."
Wine 3: Sojourn 2009 Vineyard Georges III Cabernet Sauvignon (Rutherford). Cabernet Sauvignon, US, $95. Tasting note: "This will impress red wine lovers with its sheer deliciousness. It offers waves of blackberry and blueberry jam, dark chocolate, anise and cedar wood flavors, leading to a long, spicy finish. It's a bit soft, which might limit ageability, but it is a lovely wine to drink over the next few years."
Wine 4: Hightower 2005 Red Mountain Red Red (Red Mountain). Red Blend, US, $50. Tasting note: "This well-crafted red wine is supple and smooth. It opens with scents of violets and berries, fills in with round, lush berry and cherry fruit flavors, then applies a wash of milk chocolate to the tannins."
Wine 5: Domaine François Schmitt NV Brut Rosé Pinot Noir (Crémant d'Alsace). Pinot Noir, France, $28. Tasting note: "Very pale in color, this spice and red-fruit flavored wine is refreshing and crisp. It's a light wine, cut through by acidity and floral undertones. Drink this attractive wine now."

Explanation:
Here are five red wine options that feature various spice and chocolate characteristics for you to explore.
Wine 1: This wine is a great match because it features "lots of fresh herbs and spices" alongside notes of chocolate.
Wine 2: While this wine offers herbal notes, it does not mention chocolate, though it does have a "very high yum factor" that makes it quite approachable.
Wine 3: This selection provides a "long, spicy finish" paired with dark chocolate flavors, which is perfect for your request.
Wine 4: This wine is a smooth choice that "applies a wash of milk chocolate" to the tannins, which are the compounds in wine that provide a drying sensation in your mouth.
Wine 5: This is a sparkling wine that offers "spice and red-fruit flavored" notes, though it does not contain the chocolate flavors you are looking for.

## Case 24

Request: "Hey, I need a sweet wine that tastes like chocolate and nuts for a barbecue. Can you show me something really popular that everyone will like, since I want to try something new?"

The 5 wines:
Wine 1: Cameron Hughes 2010 Lot 357 Meritage (Napa Valley). Meritage, US, $18. Tasting note: "Here's a rich, smooth wine for drinking now. It's softly luscious, packed with blackberry, cherry, anise and cedar flavors that finish with quite a bit of complexity."
Wine 2: West Cape Howe 2006 Shiraz (Western Australia). Shiraz, Australia, $18. Tasting note: "Roasted meat, floral notes, peppery spice...sounds rather nice. Add in silky tannins, hints of coffee and blueberry and a long finish, and you have a pretty wine at a realistic price. Drink now-2014."
Wine 3: Bianchi 2006 Signature Selection Pinot Grigio (Arroyo Grande Valley). Pinot Grigio, US, $19. Tasting note: "Here's an unoaked wine that will be great as a cocktail sipper, or with a wide range of foods, from veggies with a garlicky dip to roasted chicken or broiled halibut. It's bone dry and very crisp in acidity, with interesting flavors of citrus fruits, figs, green melons, wildflowers, vanilla and dusty spices."
Wine 4: Stonegate 2010 Collection Cabernet Sauvignon (California). Cabernet Sauvignon, US, $16. Tasting note: "A hard wine to like. It's o.k. for parties and such, but is pretty simple and sweet."
Wine 5: Domaine Brunet 2009 Malbec (Cahors). Malbec, France, $15. Tasting note: "A big, burly wine with attractive tannins and rich plum and dark chocolate flavors. The wine is very accessible, ready to drink, a good value."

Explanation:
Here are five wines to consider for your barbecue, though please note that most of these are not specifically described as sweet.
Wine 1: This wine does not mention chocolate or nuts, but it is "packed with blackberry, cherry" flavors, which are common fruit notes found in red wines.
Wine 2: While it lacks a sweet profile, this wine features "hints of coffee" and silky tannins, which are the textures that make a wine feel smooth and soft on the tongue.
Wine 3: This wine is described as bone dry, meaning it has no sugar, and it does not contain chocolate or nut flavors, focusing instead on "interesting flavors of citrus".
Wine 4: This is a simple and sweet wine, though it does not specifically mention chocolate or nut flavors in its description.
Wine 5: This wine offers "rich plum and dark chocolate" flavors, though it does not mention being sweet or having nut notes.

## Case 25

Request: "Can I get a cheap, strong, sweet dessert wine that tastes like nuts and feels really creamy?"

The 5 wines:
Wine 1: Longboard 2010 Late Harvest Sémillon (North Coast). Sémillon, US, $48. Tasting note: "A very good dessert wine, whose acidity provides balance to the sweet apricot, orange, vanilla and honeysuckle flavors. A bit of tease, it would score far higher with greater intensity."
Wine 2: Stephen & Walker 2009 Patrona Muscat Canelli (Alexander Valley). Muscat Canelli, US, $38. Tasting note: "This dessert wine is very sweet but not incredibly so, with a flavor like apricot and tangerine jam, drizzled with honey and vanilla extract and sprinkled with cinnamon. If that sounds delicious, it is, and the acidity makes it clean and zesty. The price isn't bad, considering that this is a full bottle, not a half bottle as so many dessert wines are."
Wine 3: Ken Forrester 2010 T Noble Late Harvest Chenin Blanc (Stellenbosch). Chenin Blanc, South Africa, $55. Tasting note: "This is a ripe, sweet and immediately attractive dessert wine, with forward aromas and flavors of dried apricot, golden raisin, papaya, honeycomb and gingered orange. Hints of sweet spice and toasted nuts unfold on the long close. It's viscous and lush, but with ample acidity to lift the finish. Drink now–2018."
Wine 4: Donovan-Parke 2011 Chardonnay (California). Chardonnay, US, $15. Tasting note: "Sweet cream, butterscotch and vanilla flavors give this wine immediate appeal. Fortunately, it also has a good core of lemons, limes and tropical fruits. The richness is balanced with crisp acidity."
Wine 5: Calcareous 2010 Zinfandel (Paso Robles). Zinfandel, US, $34. Tasting note: "This seems so sweet, it's practically a Port dessert wine. It's soft and simple, with chocolate and blackberry jam flavors."

Explanation:
Here are five dessert wines that offer a variety of sweet and rich profiles for you to explore.
Wine 1: This wine offers "sweet apricot, orange, vanilla" flavors, though the note does not mention nuttiness or a creamy texture.
Wine 2: You will find this wine "very sweet but not incredibly" so, featuring notes of honey and vanilla, though it lacks the nutty or creamy qualities you requested.
Wine 3: This selection is "viscous and lush," meaning it has a thick, creamy mouthfeel, and it features "hints of sweet spice and toasted nuts" on the finish.
Wine 4: This wine features "sweet cream, butterscotch and vanilla" flavors, which provides the creamy sensation you want, though the note does not mention nuttiness.
Wine 5: This wine is "practically a Port dessert wine," which is a style known for being strong and sweet, though it focuses on chocolate and fruit flavors rather than nuts or cream.

## Case 26

Request: "Can you find me some weird wine under 25 euros that is a bit sweet, really strong, and tastes like green apple and lemon?"

The 5 wines:
Wine 1: Stolo 2011 Chardonnay (San Luis Obispo County). Chardonnay, US, $21. Tasting note: "The combination of a cool growing region and a cool vintage have made this wine very tart, with low alcohol. Don't look for fat, opulent tropical fruits here. Instead, you'll find lemons, limes and mangoes, complex and mouthwatering."
Wine 2: McManis 2010 Pinot Grigio (California). Pinot Grigio, US, $10. Tasting note: "This is a sweet, softly simple wine whose apricot, citrus and peach flavors will satisfy those looking for a decent everyday white wine."
Wine 3: Château Julien 2005 Private Reserve Syrah (Monterey County). Syrah, US, $36. Tasting note: "If you're looking for a soft, sweetish wine, here's one. It has flavors of ripe red and black cherries, currants, dark chocolate, root beer and licorice, and tastes like a fruit and honey energy bar."
Wine 4: Château de Brigue 2016 Brigue Vin de Provence Rosé (Côtes de Provence). Rosé, France, $10. Tasting note: "This is a lightly fruity wine with attractive acidity and citrus and apricot flavors. It is light and lively, fresh and crisp. There is a just a touch of spice and pepper at the end. Drink now."
Wine 5: Kenefick Ranch 2012 Pickett Road White (Calistoga). Rhône-style White Blend, US, $24. Tasting note: "This is an easy-drinking wine, with ripe, forward citrus, peach and tropical fruit flavors. There's just enough acidity to balance the sweetness. The blend is Marsanne, Grenache Blanc and Viognier."

Explanation:
Here are five wines that explore different aspects of your request for citrusy and sweet flavors.
Wine 1: This wine features "lemons, limes and mangoes" but is not sweet and has low alcohol, which means it is not strong.
Wine 2: This is a "sweet, softly simple wine" that offers citrus flavors, though it is not described as strong.
Wine 3: While this is a "soft, sweetish wine," it does not have the green apple or lemon flavors you requested.
Wine 4: This wine has "citrus and apricot flavors" and acidity, which is the tartness that makes a wine taste crisp, but it is not sweet or strong.
Wine 5: This wine has "ripe, forward citrus" flavors and enough sweetness to balance the acidity, though it does not mention being strong.

## Case 27

Request: "Can I get a safe, non-sweet, strong wine under 15 euros that tastes like dark berries, feels crisp while I watch a film, and is something new I can't go wrong with?"

The 5 wines:
Wine 1: Château Maucaillou 2014  Moulis-en-Médoc. Bordeaux-style Red Blend, France, $20. Tasting note: "A ripe, juicy and smoky wine that is already attractive to drink. It has soft tannins, ripe red berries with acidity and black currants at the end. Drink this fine wine from 2020."
Wine 2: Renwood 2004 Grandmere Zinfandel (Amador County). Zinfandel, US, $30. Tasting note: "If this wine had greater acidity for crispness, it would be near perfect, but as it stands, it's too soft. Too bad, because the flavors, of blackberries, cassis, chocolate, anise, mint and smoky vanilla, are totally delicious. The flabbiness is cause for concern."
Wine 3: Peace Water 2014 Grateful Red (North Coast). Red Blend, US, $35. Tasting note: "This firmly built wine is big in flavor and bolstered by a broad layer of fine-grained tannins. It tastes like blackberries, cranberries and dark chocolate. This wine should improve and soften a bit after 2019."
Wine 4: Fournier Père et Fils 2009 Les Belles Vignes Rosé Pinot Noir (Sancerre). Pinot Noir, France, $26. Tasting note: "The crispness and acidity are very evident in this bright, fresh, strawberry-flavored wine. Drink soon for its delicious liveliness."
Wine 5: Marquis de Goulaine 2013 Cuvée du Millénaire Sur Lie  (Muscadet Sèvre et Maine). Melon, France, $14. Tasting note: "The wine tastes richer and more full-bodied than its light alcohol would suggest. That's good, with plenty of fresh fruits that also have a creamy texture and bright acidity that is fully integrated with the mineral texture and crisp aftertaste. Drink now."

Explanation:
Here is a selection of wines to consider for your movie night based on your preferences.
Wine 1: This wine offers "ripe red berries with acidity" which provides the crispness you enjoy, though the note does not mention its sweetness level.
Wine 2: You will find delicious flavors of blackberries and cassis, but the note mentions it lacks the "greater acidity for crispness" you are looking for.
Wine 3: This bold wine features flavors of blackberries and dark chocolate, though the note does not specify if it is sweet or how crisp it feels.
Wine 4: This wine is very fresh and bright, and the "crispness and acidity are very evident" while you enjoy the strawberry flavors, though it does not mention sweetness.
Wine 5: This wine fits your budget and offers a "crisp aftertaste" with a creamy texture, which refers to how smooth the wine feels in your mouth, though it does not mention sweetness.

## Case 28

Request: "I am looking for a sweet dessert wine that feels warming. Do you have anything like that?"

The 5 wines:
Wine 1: Carol Shelton NV Black Magic Late Harvest Zinfandel (Sonoma County). Zinfandel, US, $20. Tasting note: "Other than being very sweet, this dessert wine has little to recommend it. It's soft and rich in white sugar flavors, with traces of oranges, red currants, chocolate and anise. High alcohol gives it a peppery burn."
Wine 2: Midnight 2006 Synnove Petite Verdot (Paso Robles). Petite Verdot, US, $22. Tasting note: "Raisins and chocolate are the dominant themes of this rather sweet, tannic wine. It's very full-bodied and soft in acidity, and it finishes a bit hot."
Wine 3: Ideology 2013 Estate Cabernet Sauvignon (Oak Knoll District). Cabernet Sauvignon, US, $65. Tasting note: "Chocolate, cherry and coconut flavors make this mild-mannered wine inviting and luxurious. It shows soft tannin, plenty of toasted oak and a succulent finish."
Wine 4: Bründlmayer 2010 Kammerner Lamm Erste Lage Reserve Grüner Veltliner (Kamptal). Grüner Veltliner, Austria, price unknown. Tasting note: "Intensely rich wine that flows opulently. Rounded warm and concentrated, it has spice, pepper as well as pineapple and peach fruit. It is not sweet but the unctuous character makes it feel so. Needs at least five years in bottle."
Wine 5: Château Julien 2005 Private Reserve Syrah (Monterey County). Syrah, US, $36. Tasting note: "If you're looking for a soft, sweetish wine, here's one. It has flavors of ripe red and black cherries, currants, dark chocolate, root beer and licorice, and tastes like a fruit and honey energy bar."

Explanation:
Here are five wines that offer a range of sweet and warming characteristics for you to explore.
Wine 1: This wine is very sweet and provides a warming sensation because its "high alcohol gives it a peppery burn," which is the heat you feel in your throat from the alcohol content.
Wine 2: This is a sweet, full-bodied wine that feels warming as it "finishes a bit hot," a term used to describe the noticeable heat from alcohol at the end of a sip.
Wine 3: While this wine is not explicitly described as sweet, it offers a luxurious and warming experience with "chocolate, cherry and coconut flavors" and soft tannins, which are the compounds that provide structure and a drying sensation in the mouth.
Wine 4: Although this wine is not actually sweet, its "unctuous character," meaning it has an oily or rich texture, makes it feel that way while providing a rounded and warming experience.
Wine 5: This is a soft, sweetish wine that feels warming and indulgent because it "tastes like a fruit and honey energy bar."

## Case 29

Request: "Can you recommend a safe, can't-go-wrong sweet dessert wine from Chile that tastes like plum and would be good to drink at a barbecue?"

The 5 wines:
Wine 1: Carol Shelton NV Black Magic Late Harvest Zinfandel (Sonoma County). Zinfandel, US, $20. Tasting note: "Other than being very sweet, this dessert wine has little to recommend it. It's soft and rich in white sugar flavors, with traces of oranges, red currants, chocolate and anise. High alcohol gives it a peppery burn."
Wine 2: Picolino 2012 Suprafabulicious Red (Priorat). Red Blend, Spain, $25. Tasting note: "The goofy name is questionable, but the wine is excellent. Raspberry, plum and minerally aromas lead to a tight, structured palate with flavors of berry fruits and chocolate. This wine end with an aggressive and slightly hot finish that contains cherry and plum flavors. Drink through 2019."
Wine 3: Bogle 2009 Petite Sirah (California). Petite Sirah, US, $11. Tasting note: "With sweet berry, cherry and spice flavors, this is a fine wine for drinking now with everyday fare. It's soft and a little sweet, with bracing tannins."
Wine 4: Shenandoah Vineyards 2013 Black Muscat Muscat Hamburg (Amador County). Muscat Hamburg, US, $12. Tasting note: "This dessert-style wine is very fruity, quite sweet and boosted in alcohol. It has a spicy, earthy aroma, lots of plum and prune flavors, a rich mouthfeel and lingering finish."
Wine 5: David Clinton 2012 Forté Unti Vineyard Zinfandel (Dry Creek Valley). Zinfandel, US, $24. Tasting note: "A thick, sweet and meaty dessert wine made from older vines, this offers a richness of Dr Pepper, baked plum and dried cherry."

Explanation:
Here are five dessert-style wines that feature sweet or fruity profiles for your barbecue.
Wine 1: This wine is "very sweet" and rich, though it does not mention plum flavors.
Wine 2: This red blend offers "cherry and plum flavors" and a structured palate, which refers to the balance of tannins, acidity, and alcohol in the wine.
Wine 3: This wine is "soft and a little sweet" with berry flavors, though it does not specifically mention plum.
Wine 4: This dessert-style wine is "quite sweet" and features plenty of plum and prune flavors.
Wine 5: This is a "thick, sweet and meaty" wine that includes notes of baked plum.

## Case 30

Request: "Hi, I need a sweet red wine to drink at a barbecue today."

The 5 wines:
Wine 1: Casa Santos Lima 2016 Bonavita Red (Lisboa). Portuguese Red, Portugal, $10. Tasting note: "This wine has a lively, open and fruity side that promises plenty of good barbecues. Red fruits and acidity lie easily together. Drink now."
Wine 2: J. Portugal Ramos 2012 Loios Tinto Red (Alentejano). Portuguese Red, Portugal, $10. Tasting note: "A rich, fruity wine that's ready to drink now, especially with a barbecue. There are swathes of red fruits, light tannins and attractive juicy acidity. Drink this year."
Wine 3: Quinta da Lagoalva de Cima 2015 Espirito Lagoalva Red (Tejo). Portuguese Red, Portugal, $12. Tasting note: "This is a simple soft red-fruited wine, designed for drinking with barbecues. With spicy fruit, attractive acidity and a soft, juicy texture, the wine is ready now."
Wine 4: Falua 2014 Reserva Touriga Nacional-Cabernet Sauvignon (Tejo). Touriga Nacional-Cabernet Sauvignon, Portugal, $15. Tasting note: "This warm, ripe wine is open and ready to drink. With its bold red fruit and generous, well-integrated tannins, it's made for barbecues. Drink now."
Wine 5: Clayhouse 2008 Malbec (Paso Robles). Malbec, US, $15. Tasting note: "Bring on the BBQ and don't worry about analyzing this lusty red wine. It's full-bodied and dry, and blasts off in the mouth with explosive blackberries, currants, mulberries, leather, mocha, violets and spices. Super-easy to drink, and to like."

Explanation:
Here are five red wines that are well-suited for a barbecue setting.
Wine 1: This wine has a "lively, open and fruity" profile, though the note does not mention if it is sweet.
Wine 2: It is a "rich, fruity wine" with light tannins, which are the compounds that provide a drying sensation in the mouth, though it does not specify sweetness.
Wine 3: This is a "simple soft red-fruited wine" that is easy to drink, but the note does not indicate if it is sweet.
Wine 4: This "warm, ripe wine" is ready to drink, although the provided information does not state whether it is sweet.
Wine 5: This is a full-bodied wine, meaning it feels heavy in the mouth, but it is explicitly described as "full-bodied and dry" rather than sweet.

## Case 31

Request: "Can I get a sweet, light, sparkling wine for Christmas dinner?"

The 5 wines:
Wine 1: Kilikanoon 2014 Killerman's Run Cabernet Sauvignon (Clare Valley). Cabernet Sauvignon, Australia, $20. Tasting note: "For $20, you could do a lot worse than to sample this wine, which boasts plenty of varietal character and ample quality. Cedar, tobacco, cassis and dark chocolate suggest a fully ripe wine, while the the structure remains fine and linear, with gentle, cocoa-powder-textured tannins that line the finish. Drink now–2025."
Wine 2: Dauvergne & Ranvier 2012 Grand Vin  (Gigondas). Rhône-style Red Blend, France, $38. Tasting note: "This is an impressive, well-endowed wine, bursting with superripe cherries, cinnamon and vanilla notes. It's full-bodied, velvety textured and warm, picking up dark chocolate notes on the long, dry finish. It's drinkable now, but worth holding through 2018 for a more savory experience."
Wine 3: La Storia by Trentadue 2009 Estate Petite Sirah (Alexander Valley). Petite Sirah, US, $25. Tasting note: "A little too sweet and soft. Tastes almost like a melted chocolate, red cherry and anise dessert. The finish is hot, too, making this wine pretty rustic. But it sure is delicious."
Wine 4: Esser Cellars 2005 Zinfandel (California). Zinfandel, US, $10. Tasting note: "Too sweet by far for a table wine, with simple, medicinal cherry and blackberry flavors and a harshly tannic mouthfeel."
Wine 5: Carol Shelton NV Black Magic Late Harvest Zinfandel (Sonoma County). Zinfandel, US, $20. Tasting note: "Other than being very sweet, this dessert wine has little to recommend it. It's soft and rich in white sugar flavors, with traces of oranges, red currants, chocolate and anise. High alcohol gives it a peppery burn."

Explanation:
Here is a selection of wines to consider for your Christmas dinner.
Wine 1: This wine does not mention being sweet, light, or sparkling, but it does feature "plenty of varietal character" which refers to the distinct flavors typical of the Cabernet Sauvignon grape.
Wine 2: While this wine is not sweet, light, or sparkling, it is "full-bodied, velvety textured" which means it has a heavy, smooth mouthfeel.
Wine 3: This wine is not sparkling, but it is "a little too sweet" and soft, meaning it lacks the sharp tannins that create a drying sensation in the mouth.
Wine 4: This wine is not sparkling, but it is "too sweet by far" and has a harsh tannic mouthfeel, referring to the bitter compounds found in grape skins.
Wine 5: This is a dessert wine that is "very sweet" but it is not sparkling and has a high alcohol content.

## Case 32

Request: "Can you help me pick a safe, foolproof rosé that tastes like tropical fruit and red berries for a pizza night?"

The 5 wines:
Wine 1: Le P'tit Paysan 2011 Pierre's Pirouette Rosé of Mourvèdre (San Benito County). Mourvèdre, US, $18. Tasting note: "A lovely rosé, dry and crisp, with peach skin, orange, strawberry and white pepper flavors, highlighted by brisk acidity. Would score higher if not for a certain heaviness."
Wine 2: MCV 2012 Pink Rosé (Paso Robles). Rosé, US, $16. Tasting note: "This is a big, rich rosé, and a very delicious one. With fairly high alcohol, it's full-bodied, with complex flavors of orange peel, peach, watermelon, vanilla and spices. Perfect with paella or anything with ham."
Wine 3: Wölffer 2007 Rosé (The Hamptons, Long Island). Rosé, US, $15. Tasting note: "This is a lovely New York rosé, with its lemon, strawberry and spice nose and its rounded but fresh fruit flavors. Clean but with complexity, it's a sip that can handle richer dishes—think oysters, poultry."
Wine 4: Domaine Jacourette 2012 L'Ange et Luce Rosé (Côtes de Provence). Rosé, France, $15. Tasting note: "Bright, light and totally fresh, this is a delightful rosé. It has wild strawberry flavors, laced with acidity. There's some spice as well, giving a balanced wine. It is fine both as an aperitif and with food."
Wine 5: Domaine Guillaman 2012 Rosé (Côtes de Gascogne). Rosé, France, $13. Tasting note: "Soft and fruity, this is an attractive, light and perfumed rosé. It has delicious vanilla flavors, red and white fruits all laced with a good citrus element and a bright aftertaste. Screwcap."

Explanation:
Here are five rosé options that offer a variety of fruit-forward profiles for your pizza night.
Wine 1: This wine features "peach skin, orange, strawberry" flavors, though the note does not mention if it is sweet or dry, which refers to whether the wine has residual sugar.
Wine 2: You will find "complex flavors of orange peel" and peach in this full-bodied wine, a term meaning it feels heavy or thick in your mouth.
Wine 3: This selection offers "lemon, strawberry and spice" notes, though the tasting note does not specify if it has the tropical fruit profile you are looking for.
Wine 4: This wine highlights "wild strawberry flavors" and acidity, which is the tart or zesty sensation that makes your mouth water, though it does not mention tropical fruit.
Wine 5: This option is "soft and fruity" with a mix of red and white fruits, though it does not explicitly mention tropical fruit flavors.

## Case 33

Request: "Can I get a sparkling wine that is a little sweet and not too heavy, with honey and flower tastes and a juicy feel, to drink on a quiet evening at home for under 15 euros?"

The 5 wines:
Wine 1: Domaine des Baumard NV Bulles d'Or Sparkling (Vin Pétillant). Sparkling Blend, France, price unknown. Tasting note: "A lightly sparkling wine, this is refreshing and softly sweet with notes of honey and delicate acidity. Because it is low alcohol, it makes a delicious apéritif or accompaniment to dessert."
Wine 2: Williams Selyem 2005 Drake Estate Vineyard Blanc de Noir Sparkling (Russian River Valley). Sparkling Blend, US, $50. Tasting note: "Sparkling wine from Williams Selyem? Yes, in tiny quantities, in this case only 100 cases. The wine is dry and rich in lime, raspberry, mineral and yeast flavors, but a little rough, lacking the finesse you want in a fine bubbly."
Wine 3: Cave Extrême NV South Extrême Extra Brut Sparkling (Argentina). Sparkling Blend, Argentina, $8. Tasting note: "If you're looking for a pedestrian but true sparkling wine for under $10, this Chenin Blanc-based bubbly from Argentina is solid, a touch yeasty and dry. It tastes much like a Loire Valley sparkler, with baked apple, apricot and peach pit flavors. On the negative side, it's fairly foamy across the tongue and doesn't have a top-grade mouthfeel."
Wine 4: Marquis de la Tour NV Rosé Brut Sparkling (Vin Mousseux). Sparkling Blend, France, $12. Tasting note: "Light, fruity and medium sweet, this is a pleasant, strawberry-flavored sparkling wine that lacks some acidity. It's best as an apéritif."
Wine 5: Campolargo 2009 Borga Bruto Sparkling (Bairrada). Portuguese Sparkling, Portugal, $34. Tasting note: "This sparkling wine is fresh and crisp. With a creamy texture and a touch of toast, it is very complete and perfumed, with bright acidity to finish. Drink this fragrant wine now."

Explanation:
Here are five sparkling wines to consider for your quiet evening at home.
Wine 1: This wine is a great match because it is "softly sweet with notes of honey" and has a light, refreshing feel.
Wine 2: This wine does not fit your request for sweetness as it is "dry and rich" in flavor, and it is also over your budget.
Wine 3: While this is an affordable option, it is "a touch yeasty and dry," meaning it lacks the sweetness you are looking for.
Wine 4: This is a "light, fruity and medium sweet" option that fits your budget, though the note does not mention honey or flower flavors.
Wine 5: This wine is "fragrant" and perfumed, but it does not mention being sweet and is priced well above your 15 euro limit.

## Case 34

Request: "Do you have any sparkling wine that tastes like red berries and honey with a really creamy feel?"

The 5 wines:
Wine 1: Bodkin NV Extra Dry Cuvee Januariis Blanc de Sauvignon Blanc (Lake County). Sauvignon Blanc, US, $22. Tasting note: "A slightly different flavor spectrum makes this pale-colored, lean and crisp sparkling wine stand out. With notes of honeydew melon and cucumber, and great balance from juicy acidity, it tastes slightly sweet and as refreshing as those fruit descriptors would suggest."
Wine 2: Les Rocailles NV Caprice Gamay (Vin de France). Gamay, France, $24. Tasting note: "Sweet and sparkling, this light, fresh wine is delicious on a hot day or as an apéritif. It is crisp with red berry fruits and a soft, sweet aftertaste that is cut with acidity."
Wine 3: Giacomo Vico 2008 Birbet Brachetto (Piedmont). Brachetto, Italy, $17. Tasting note: "Here's a ruby-colored sparkling dessert wine that would pair with chocolate-covered strawberries, panna cotta or apricot tart. Fruity and cheerful, aromas here include raspberry, white cherry and cranberry. Creamy foaming is capped by bright crispness to keep the mouth refreshed."
Wine 4: Cesarini Sforza 2007 Tridentum Brut Rosé Pinot Nero (Trento). Pinot Nero, Italy, $24. Tasting note: "Here's a delightful sparkling wine that offers berry aromas and a touch of flint. The palate opens with rather large bubbles, but delivers fresh strawberry, white cherry and pink grapefruit flavors that finish with a note of walnut."
Wine 5: Cave Extrême NV South Extrême Extra Brut Sparkling (Argentina). Sparkling Blend, Argentina, $8. Tasting note: "If you're looking for a pedestrian but true sparkling wine for under $10, this Chenin Blanc-based bubbly from Argentina is solid, a touch yeasty and dry. It tastes much like a Loire Valley sparkler, with baked apple, apricot and peach pit flavors. On the negative side, it's fairly foamy across the tongue and doesn't have a top-grade mouthfeel."

Explanation:
Here are five sparkling wine options that explore different flavor profiles and textures to help you find what you enjoy.
Wine 1: This wine does not feature red berries or honey, but it offers a "lean and crisp" profile, meaning it has a sharp, refreshing acidity that makes your mouth water.
Wine 2: This wine is a great match because it is "crisp with red berry fruits" and has a soft, sweet finish, though it does not specifically mention honey.
Wine 3: This is an excellent choice as it features red berry notes and a "creamy foaming" texture, which refers to the soft, smooth sensation of the bubbles on your tongue.
Wine 4: This wine provides the red berry flavors you are looking for, though it does not mention honey and has "rather large bubbles" that feel more prickly than creamy.
Wine 5: This wine does not contain red berries or honey, and it is described as "fairly foamy" rather than creamy, which means the bubbles feel more aggressive and bubbly in the mouth.

## Case 35

Request: "Can you help me find a strong, heavy dessert wine that tastes sweet like lemon and feels really juicy?"

The 5 wines:
Wine 1: Rebusity 2012 Chardonnay (California). Chardonnay, US, $10. Tasting note: "A generous, smooth texture and nicely bright flavors of lemon, lime and apple make this a satisfying wine. It is medium to full bodied, soft in acidity, but fresh in flavor. It should be a winner for large groups."
Wine 2: Ramos-Pinto 2014 Duas Quintas Branco White (Douro). Portuguese White, Portugal, $12. Tasting note: "This is a bright lemon and grapefruit flavored wine that has lively acidity and the lightest touch of mineral texture. It's crisp, refreshing and will be ready to drink from mid-2016."
Wine 3: Longboard 2010 Late Harvest Sémillon (North Coast). Sémillon, US, $48. Tasting note: "A very good dessert wine, whose acidity provides balance to the sweet apricot, orange, vanilla and honeysuckle flavors. A bit of tease, it would score far higher with greater intensity."
Wine 4: Wines & Winemakers 2012 Companhia das Lezírias Catapereiro Tinto Red (Tejo). Portuguese Red, Portugal, $12. Tasting note: "A smooth and rich wine that is already delicious. It has ripe berry fruits, soft tannins and a full, juicy feel. A streak of acidity cuts through this generous wine. Drink now."
Wine 5: Michlits 2011 Biokult Grüner Veltliner Grüner Veltliner (Niederösterreich). Grüner Veltliner, Austria, $14. Tasting note: "There is an attractive lemon tang to this wine, as well as bright acidity and a creamy texture. It has plenty of fruit, and a sense of lightness that would make it a great apéritif."

Explanation:
Here are five wines to consider based on your interest in bright, citrusy, and textured flavors.
Wine 1: This wine offers "bright flavors of lemon" and a smooth texture, though it is not a dessert wine and does not mention sweetness.
Wine 2: You will find a "bright lemon and grapefruit" profile here, though it is a crisp, dry wine rather than a sweet dessert wine.
Wine 3: This is a sweet dessert wine that balances its sugar with "acidity provides balance to" citrusy notes, though it focuses more on apricot and orange than lemon.
Wine 4: This red wine has a "full, juicy feel" that matches your request, though it features berry flavors rather than lemon and is not a sweet dessert wine.
Wine 5: This wine features an "attractive lemon tang" and a creamy texture, which is a mouth-coating sensation, though it is a dry apéritif rather than a sweet dessert wine.

## Case 36

Request: "Can you recommend a smooth, light sparkling wine from a small producer that tastes like green apple and vanilla for a fish dinner?"

The 5 wines:
Wine 1: Graziano 2012 Chenin Blanc (Mendocino County). Chenin Blanc, US, $15. Tasting note: "A fresh green-apple aroma and vivid citrus and crisp apple flavors are supported by vibrant acidity in this medium-bodied wine. The texture is smooth but crisp, making lots of good food pairings come to mind, from pre-meal cheese, to salads, seafood and veggie pastas."
Wine 2: Edna Valley Vineyard 2011 Cabernet Sauvignon (Central Coast). Cabernet Sauvignon, US, $15. Tasting note: "With some blackberry, cassis and oak flavors, this is a pretty good wine. It's a little green, and the acidity is sharp. Drink up."
Wine 3: Taltarni NV T Series Chardonnay-Pinot Noir-Pinot Meunier Sparkling (Australia). Sparkling Blend, Australia, $13. Tasting note: "A terrific value in sparkling wine, this slightly copper-tinged bubbly features classy aromas of dried thyme, citrus and apple. On the light-bodied palate, there's a hint of creaminess and the merest suggestion of strawberry, although apple and citrus dominate. A great option for summer entertaining."
Wine 4: Francis Ford Coppola 2013 Diamond Collection Yellow Label Sauvignon Blanc (California). Sauvignon Blanc, US, $16. Tasting note: "This smooth wine has plenty of varietal character, from the grassy, citrus-like aromas to the lemon and green-apple flavors. Balanced and flavorful, it should pair well with seafood, goat cheese and other food choices."
Wine 5: Robert et Bernard Plageoles NV Mauzac Nature Mauzac (Gaillac). Mauzac, France, $24. Tasting note: "A lightly sparkling, earthy wine, with just off dry melon and almond flavors. A wine that is delicious as an apéritif or with lighter fish and cheese dishes."

Explanation:
Here are five wine options to consider for your fish dinner, ranging from still whites to sparkling selections.
Wine 1: This wine is not sparkling, but it features a "fresh green-apple aroma" and a smooth texture that would pair nicely with your meal.
Wine 2: This is a red wine rather than a light sparkling one, and it does not feature the green apple or vanilla flavors you requested.
Wine 3: This light-bodied sparkling wine offers a "hint of creaminess" that mimics a vanilla-like sensation, alongside the apple flavors you enjoy.
Wine 4: While this is a still wine rather than a sparkling one, it is a "smooth wine" that provides the green apple flavors you are looking for.
Wine 5: This is a "lightly sparkling" wine that works well with fish, though it features melon and almond flavors rather than green apple and vanilla.

## Case 37

Request: "Hi, I'm looking to try something new and want a white wine that tastes like flowers. Could you find me a good bottle for under 25 euros?"

The 5 wines:
Wine 1: Cascata 2006 Cascade Riesling (Finger Lakes). Riesling, US, $16. Tasting note: "This wine offers aromas of white flowers, spice and citrus. On the palate are easygoing flavors of white fruit, flowers and minerally spice. A simply good white wine with a feminine touch."
Wine 2: La Folia Winery 2013 Fiano (Sierra Foothills). Fiano, US, $26. Tasting note: "This is an interesting, dry white wine from an unusual grape variety. It's more savory than fruity, as the aromas resemble white and black pepper, while flavors are subtle and figgy. The texture is quite rich and the finish lingers nicely. It's very full-bodied for a white, and definitely worth a try."
Wine 3: Salviano 2012 Salviano  (Orvieto Classico). White Blend, Italy, $16. Tasting note: "Here's a delightful and straightforward wine that opens with a delicate fragrance of white spring flowers. The palate offers notes of tropical fruit, lemon zest and a hint of clove. It has a clean, quenching finish."
Wine 4: Dry Creek Vineyard 2008 Fumé Blanc (Sonoma County). Fumé Blanc, US, $12. Tasting note: "Great price for this unoaked white wine. It's smooth and crisp in mouthwatering acidity, with ripe flavors of citrus fruits, lemongrass, minerals and vanilla that finish with a honeyed richness. Easy to find, with production of 21,696 cases."
Wine 5: Delaney Blue Vineyards 2014 Sauvignon Blanc (Napa Valley). Sauvignon Blanc, US, $15. Tasting note: "This is an innocuous, flowery and lemony white wine priced to sell that offers a creamy texture amid a light body and soul. For picnics and larger gatherings, it'll represent well."

Explanation:
Here are five white wines that offer a variety of floral characteristics to explore.
Wine 1: This wine is a great choice because it "offers aromas of white flowers" and features a minerally spice, which refers to a taste reminiscent of wet stones or earth.
Wine 2: While this wine is savory rather than floral, it is an interesting option, though the note does not mention the floral qualities you requested.
Wine 3: This bottle is a lovely pick as it "opens with a delicate fragrance" of spring flowers and provides a clean, quenching finish.
Wine 4: This wine is smooth and crisp, but the note does not mention any floral aromas or flavors to match your request.
Wine 5: This is an "innocuous, flowery and lemony" wine, meaning it has a gentle and pleasant character that is easy to enjoy.

## Case 38

Request: "I need some wine for Christmas dinner that is strong and heavy, a little sweet, tastes like tropical fruit, and feels really juicy."

The 5 wines:
Wine 1: Dunnewood 1998 Signature Clara's Vineyard Cabernet Sauvignon (Mendocino County). Cabernet Sauvignon, US, $15. Tasting note: "Here's a wine that will surprise you. It has real richness and varietal flavor, and is dry and balanced, with the weight you want in a nice Cabernet. Might even get a little better in another year or two."
Wine 2: Château La Roche Bazin 2012  Blaye Côtes de Bordeaux. Bordeaux-style Red Blend, France, $10. Tasting note: "A wine that is well balanced with attractive ripe berry fruits and generous tannins. It has weight and richness, allowing room for the development of both the structure and the fruits. Drink from 2017."
Wine 3: One Hope 2009 Merlot (California). Merlot, US, $19. Tasting note: "A modest wine that has much to be modest about. It's dry and rather simple, with candied cherry-berry, cola and spice flavors."
Wine 4: Kuentz-Bas 2009 Trois Châteaux Muscat (Alsace). Muscat, France, $33. Tasting note: "A beautifully perfumed wine, with ripe flavors, soft and rounded, hints of tropical fruits as well as spice and honey. Intense and full-bodied."
Wine 5: MacRostie 2013 Goldrock Ridge Pinot Noir (Sonoma Coast). Pinot Noir, US, $56. Tasting note: "Light, clear and varietal, this ripe, full-bodied wine is balanced by a seasoning of forest floor, Christmas spice and cranberry-orange. The fruit is elusive against the toasty oak and integrated tannin."

Explanation:
Here are five wines to consider for your Christmas dinner based on your preferences.
Wine 1: This wine offers the "weight you want" for a heavy feel, though it is dry rather than sweet and does not feature tropical fruit flavors.
Wine 2: This red blend provides the "weight and richness" you are looking for, though it focuses on berry flavors rather than tropical fruit and is not sweet.
Wine 3: This wine is dry rather than sweet and lacks tropical fruit notes, but it does have "candied cherry-berry" flavors that some might find juicy.
Wine 4: This full-bodied wine, meaning it feels heavy and thick in your mouth, perfectly matches your request with its "hints of tropical fruits" and rounded, honeyed sweetness.
Wine 5: This is a full-bodied wine, meaning it has a heavy mouthfeel, though it features cranberry and spice notes rather than tropical fruit and is not sweet.

## Case 39

Request: "Can I get a smooth white wine that tastes like green apple? Something really popular that everyone seems to like."

The 5 wines:
Wine 1: Con un Par 2011 Albariño (Rías Baixas). Albariño, Spain, $17. Tasting note: "Apple and other white-fruit aromas are appealing. The palate on this well-priced wine is nice and juicy, with a typical blend of green apple, peach and citrus flavors. This is fresh, minerally and linear on the finish. Drink now."
Wine 2: Woodbridge by Robert Mondavi 2013 Pinot Grigio (California). Pinot Grigio, US, $8. Tasting note: "Here's a clean, dry, light-bodied white wine with green-apple and celery aromas and flavors that are very mild. The first sip is crisp and refreshing, and it turns softer and leaner on the finish."
Wine 3: Pine Ridge 2016 Chenin Blanc-Viognier (California). Chenin Blanc-Viognier, US, $16. Tasting note: "Crisp and tangy, this light-bodied wine has a (pardon the pun) piny green-apple aroma, vivid apple and lime flavors and lively acidity. It will be especially good as an apéritif to whet the appetite."
Wine 4: Eola Hills 2010 Pinot Gris (Oregon). Pinot Gris, US, $13. Tasting note: "This is a straightforward, clean, fruity wine, with a green apple flavor."
Wine 5: High Valley Vineyard 2015 Sauvignon Blanc (High Valley). Sauvignon Blanc, US, $25. Tasting note: "Crisp green-apple flavors and a touch of lime make this dry and medium-bodied wine taste clean and vibrant. It's not big or showy, but nice, tight and beautifully balanced."

Explanation:
These five popular white wines all feature the crisp green apple flavors you are looking for.
Wine 1: This wine offers a "typical blend of green apple" flavor, though the note does not specify if it is sweet or dry.
Wine 2: This is a "clean, dry, light-bodied" wine, meaning it is not sweet and feels thin in the mouth, with mild green apple notes.
Wine 3: This wine has "vivid apple and lime flavors" and is described as tangy, though the note does not mention if it is sweet.
Wine 4: This is a "straightforward, clean, fruity wine" that features a green apple flavor, though the note does not specify its sweetness level.
Wine 5: You will find "crisp green-apple flavors" in this dry wine, which means it has no detectable sugar.

## Case 40

Request: "Can I get a light, sweet rosé that tastes like red berries and feels really fresh for under 15 euros to drink while watching a film?"

The 5 wines:
Wine 1: José Maria da Fonseca 2013 Periquita Rosé (Península de Setúbal). Rosé, Portugal, $11. Tasting note: "An instantly enjoyable, balanced rosé. It's fresh, clean and full of red berry fruits, with a crisp finish. Drink now."
Wine 2: Domaine Matthias et Emile Roblin 2013 Origine Rosé Rosé (Sancerre). Rosé, France, $30. Tasting note: "A fragrant, fresh rosé that is full of red fruits and tight acidity. Crisp and bright, it makes a delicious summer refresher. Drink now."
Wine 3: Domaine Saint-André de Figuière 2009 Vieilles Vignes Rosé (Côtes de Provence). Rosé, France, price unknown. Tasting note: "A fresh rosé, so crisp, bright and lively. This is real pleasure, the red berry fruits bursting out of the glass, lifted by delicious acidity. Very crisp, pure in taste."
Wine 4: Diamond Ridge Vineyards NV 2 Jakes Rosé (California). Rosé, US, $10. Tasting note: "A good deal for a dry rosé that's almost red like a light Pinot Noir. Very low in alcohol at 12.5%, it's light throughout with layers of peach and grenadine."
Wine 5: Quinta da Lagoalva de Cima 2016 Espirito Lagoalva Rosé (Tejo). Rosé, Portugal, $12. Tasting note: "This is a light, bright rosé that is made to drink as young as possible. It is crisp with raspberry fruit and gentle acidity. Drink now."

Explanation:
Here are five rosé options to consider for your movie night based on your preferences.
Wine 1: This wine is a great choice because it is "full of red berry fruits" and has a crisp finish, though the note does not mention if it is sweet.
Wine 2: This selection is "full of red fruits" and offers a fresh experience, but it exceeds your budget and the note does not specify if it is sweet.
Wine 3: You will find that the "red berry fruits bursting" out of the glass make this a lively choice, though the price is unknown and the note does not mention sweetness.
Wine 4: This wine is light and affordable, though it is described as dry—meaning it lacks the sugary taste of a sweet wine—and features notes of peach and grenadine.
Wine 5: This is a "light, bright rosé" that features raspberry flavors, though the note does not explicitly state if it is sweet.

## Case 41

Request: "I am looking for a sweet New Zealand dessert wine that tastes like chocolate and feels juicy."

The 5 wines:
Wine 1: Whitehaven 2007 Sauvignon Blanc (Marlborough). Sauvignon Blanc, New Zealand, $22. Tasting note: "With 75,000 cases of this wine now coming to the U.S., it has to be one of the more ubiquitous New Zealand offerings. Thankfully, the quality is very good, with ripe nectarine aromas and flavors touched by just a slight varietally correct grassiness. Long and mouthwatering on the finish."
Wine 2: Rippon 2011 Rippon Mature Vine Pinot Noir (Central Otago). Pinot Noir, New Zealand, $68. Tasting note: "This is a sexy wine from one of New Zealand's biodynamic stars. The aroma is a heady blend of cinnamon and earth notes, alongside game, chocolate, ripe red fruits, warm stones, and forrest floor. The palate manages to walk a line between plush and tart, savory and silky, and powerful and elegant. Drink now–2024."
Wine 3: Château Bonnet 2013  Bordeaux Blanc. Bordeaux-style White Blend, France, $16. Tasting note: "With its green, herbal aromas, this wine could come from New Zealand. It's crisp with intense gooseberry and packed with citrus and green apple flavors. Drink now."
Wine 4: Château Julien 2005 Private Reserve Syrah (Monterey County). Syrah, US, $36. Tasting note: "If you're looking for a soft, sweetish wine, here's one. It has flavors of ripe red and black cherries, currants, dark chocolate, root beer and licorice, and tastes like a fruit and honey energy bar."
Wine 5: Occasio 2012 Heritage Cabernet Sauvignon (Livermore Valley). Cabernet Sauvignon, US, $50. Tasting note: "A tempting, well-balanced wine from a tiny artisan winery, this is medium bodied but packs in a great array of ripe fruit and dark chocolate flavors. Firm tannins and acidity lift it and keep it lively through the finish. It tastes great now but will improve through 2020."

Explanation:
Here is a selection of wines that explore different flavor profiles and characteristics.
Wine 1: This wine does not taste like chocolate or feel sweet, but it is "long and mouthwatering on the finish," which means it leaves a pleasant, juicy sensation in your mouth.
Wine 2: While this is not a sweet dessert wine, it features "a heady blend of" chocolate and red fruit notes, and its plush texture provides a soft, juicy mouthfeel.
Wine 3: This wine does not taste like chocolate or feel sweet, but it is "crisp with intense gooseberry" flavors, which refers to a tart, juicy fruit profile.
Wine 4: This wine fits your request well because it is a "soft, sweetish wine" that features dark chocolate flavors and a juicy, fruit-forward taste.
Wine 5: Although this is not a sweet dessert wine, it is a "well-balanced wine" that offers a juicy, lively finish and rich dark chocolate flavors.

## Case 42

Request: "Can you help me pick a nice red wine for a romantic dinner tonight?"

The 5 wines:
Wine 1: Monticello Vineyards 2006 Estate Grown Merlot (Oak Knoll District). Merlot, US, $34. Tasting note: "A perfectly fine, full-bodied red wine. Dry and tannic, it has ripe cherry and some overripe raisin and prune notes, wrapped into fancy tannins. Drink now."
Wine 2: Adler Fels 2006 Cabernet Sauvignon (Russian River Valley). Cabernet Sauvignon, US, $25. Tasting note: "An okay red wine. It's soft, dry and common in structure, with thin flavors of blackberries, spices and a touch of oak."
Wine 3: Camp 2014 Merlot (Sonoma County). Merlot, US, $18. Tasting note: "This is an amazing wine at this price point, fun and easily enjoyable in its mix of soft, velvety red fruit and firm grip of tannin, backed by plenty of acidity. Stock up for larger gatherings and for midweek meals."
Wine 4: Chateau Ste. Michelle 2009 Indian Wells Merlot (Columbia Valley (WA)). Merlot, US, $18. Tasting note: "An elegant wine, with nicely framed red berry fruit flavors. Hints of dried herbs and modest tannins put everything in balanced proportion."
Wine 5: Roger et Didier Raimbault 2010  Sancerre. Pinot Noir, France, $45. Tasting note: "Smooth and softly textured, this is an attractive red wine. It has ripe berry fruits, gentle tannins that are enough to bring out the wood and spice flavors. Give the wine two years."

Explanation:
Here are five red wine options to consider for your romantic dinner tonight.
Wine 1: This full-bodied wine is "wrapped into fancy tannins," which are the compounds that provide a drying sensation in your mouth, though the note does not mention if it is sweet.
Wine 2: This option offers "thin flavors of blackberries" and is soft, though the note does not specify if it is sweet.
Wine 3: This wine is "fun and easily enjoyable" with a velvety texture, though the note does not mention if it is sweet.
Wine 4: This is an "elegant wine" with balanced flavors, though the note does not specify if it is sweet.
Wine 5: This is an "attractive red wine" that is smooth and softly textured, though the note does not mention if it is sweet.

## Case 43

Request: "Could you help me find a red wine from South Africa for under 15 euros to give to my boss? I'd like something not sweet at all, but warming, with cherry and dark berry flavors and not too heavy."

The 5 wines:
Wine 1: Lulu B. 2009 Cabernet Sauvignon (California). Cabernet Sauvignon, US, $7. Tasting note: "Here's a wine you can serve your guests at a big party and not have to worry about price. It's dry and fruity enough to work with anything calling for a robust red wine."
Wine 2: Collier Falls 2009 Late Harvest Primitivo (Dry Creek Valley). Primitivo, US, $28. Tasting note: "Sweet, but not very, and lacks the rich opulence you want in a dessert red wine. Shows plenty of raspberry and cherry flavor, but would benefit from greater intensity and sweetness."
Wine 3: Château Julien 2005 Private Reserve Syrah (Monterey County). Syrah, US, $36. Tasting note: "If you're looking for a soft, sweetish wine, here's one. It has flavors of ripe red and black cherries, currants, dark chocolate, root beer and licorice, and tastes like a fruit and honey energy bar."
Wine 4: Giacomo Vico 2010 Birbet Brachetto (Piedmont). Brachetto, Italy, $18. Tasting note: "Here's a sweet red sparkling wine that could pair with baked cheese appetizers, or chocolate-based desserts. It opens with a pretty ruby color and aromas of black cherry and raspberry."
Wine 5: Henry Fessy 2012 Nouveau  (Beaujolais-Villages). Gamay, France, $10. Tasting note: "Banana and ripe red-berry notes create the attractive open of this bright wine. It comes with a raw edge, but if slightly chilled it would make for a fine apéritif."

Explanation:
Here is a selection of wines to consider for your gift, though please note that none of these options are from South Africa.
Wine 1: This wine is "dry and fruity enough" to work well, meaning it is not sweet, though the note does not mention cherry or dark berry flavors.
Wine 2: It offers the cherry flavors you requested, but the note mentions it is "sweet, but not very," which may not meet your preference for a wine that is not sweet at all.
Wine 3: While it features the cherry and dark berry flavors you like, it is described as a "soft, sweetish wine," which contradicts your request for something not sweet.
Wine 4: This wine provides the cherry and raspberry notes you enjoy, but it is a "sweet red sparkling wine," which is a bubbly wine with a high sugar content, so it does not fit your request.
Wine 5: This wine features "ripe red-berry notes" and is a light-bodied option, though the note does not specify if it is sweet or warming.

## Case 44

Request: "Can you recommend a safe sparkling wine for pizza night that won't go wrong, because I'm curious and want to try something new?"

The 5 wines:
Wine 1: Wine for Food 2006 Wine for Pizza Sangiovese (Italy). Sangiovese, Italy, $11. Tasting note: "Here's a succulent and chewy red wine (“a wine for pizza”) with the prerequisite spice, blackberry aromas and natural acidity to pair with cooked tomato, oregano or stringy mozzarella. The wine is soft, smooth and easy in the mouth."
Wine 2: Duchessa Lia 2007  Barbera d'Asti. Barbera, Italy, $10. Tasting note: "Crisp and light on its feet, this easy-drinker serves up exotic aromas of ginger backed by raspberry jam, tobacco and strawberry liqueur flavors that show just a bit of persistence. Very impressive for the price. With nonexistent tannin, this wine would be a perfect choice for pizza night."
Wine 3: Castello d'Alba 2009 Tuga Red (Douro). Portuguese Red, Portugal, $10. Tasting note: "Lightweight, attractive, very juicy wine. It is a great pizza wine, with its edge of tannins and lively acidity. Drink this year."
Wine 4: Villa Spinosa 2009  Valpolicella Classico. Corvina, Rondinella, Molinara, Italy, $14. Tasting note: "This is the ultimate pizza wine because, well, it shares many aromatic qualities with our favorite Italian pies. You'll detect dried oregano, green tomato and smoked ham. The wine's sour close would cut clean through melted cheese."
Wine 5: Laetitia 2008 Brut de Blancs Sparkling (Arroyo Grande Valley). Sparkling Blend, US, $28. Tasting note: "Good price for a sparkling wine this delicious and refined. Offers lots of bubbly pleasure, with orange, lime, vanilla, honey and yeasty flavors. Made from Chardonnay and Pinot Blanc."

Explanation:
Here are five wine options to consider for your pizza night, though please note that only the final selection is a sparkling wine.
Wine 1: This red wine is a "succulent and chewy" choice that pairs well with pizza ingredients like tomato and mozzarella, though it is not a sparkling wine.
Wine 2: With "nonexistent tannin"—which refers to the bitter, drying sensation in your mouth—this light red wine is an easy-drinking option, but it is not sparkling.
Wine 3: This is a "lightweight, attractive, very juicy" red wine that works well with pizza, but it does not contain the bubbles you are looking for.
Wine 4: This red wine is considered the "ultimate pizza wine" because its flavors complement Italian pies, though it is not a sparkling variety.
Wine 5: This is a sparkling wine that "offers lots of bubbly pleasure" with citrus and vanilla notes, making it the only option on this list that fits your request for bubbles.

## Case 45

Request: "I am looking for a sparkling wine that tastes like cherry, and I want to spend under 15 euros."

The 5 wines:
Wine 1: Cave Extrême NV South Extrême Extra Brut Sparkling (Argentina). Sparkling Blend, Argentina, $8. Tasting note: "If you're looking for a pedestrian but true sparkling wine for under $10, this Chenin Blanc-based bubbly from Argentina is solid, a touch yeasty and dry. It tastes much like a Loire Valley sparkler, with baked apple, apricot and peach pit flavors. On the negative side, it's fairly foamy across the tongue and doesn't have a top-grade mouthfeel."
Wine 2: Laetitia 2008 Brut de Blancs Sparkling (Arroyo Grande Valley). Sparkling Blend, US, $28. Tasting note: "Good price for a sparkling wine this delicious and refined. Offers lots of bubbly pleasure, with orange, lime, vanilla, honey and yeasty flavors. Made from Chardonnay and Pinot Blanc."
Wine 3: Sonoma Coast Vineyards 2007 Sparkling (Sonoma Coast). Sparkling Blend, US, $25. Tasting note: "Excellent price for a coastal sparkling wine made from the superior grape varieties of Pinot Noir and Chardonnay. Rich and ripe in strawberries, limes and vanilla, it has a doughy yeastiness, with crisp acidity and a dry finish."
Wine 4: Anna Spinato 2012 4or Extra Dry  (Prosecco). Glera, Italy, $18. Tasting note: "Also available in a 187-ml bottle, this refreshing sparkling wine opens with subtle tones of stone fruit and citrus with subtle sweetness on the close. The quality of the perlage is tight and sharp."
Wine 5: Korbel NV Chardonnay  (California). Champagne Blend, US, $12. Tasting note: "Good price for a sparkling wine of this quality. It's smooth and creamy, with layers of Mandarin orange, peach, vanilla and smoky yeast that finish with a honeyed richness."

Explanation:
Here are five sparkling wines to consider based on your search criteria.
Wine 1: This wine does not mention cherry flavors, but it is a "solid, a touch yeasty" option, meaning it has a pleasant bread-like aroma common in sparkling wines.
Wine 2: This wine does not mention cherry flavors, but it offers "bubbly pleasure" with citrus and vanilla notes, though it is priced above your budget.
Wine 3: While this wine is over your budget, it is "rich and ripe in strawberries," which is a red fruit flavor profile similar to what you are looking for.
Wine 4: This wine does not mention cherry flavors, but it features a "tight and sharp" perlage, which refers to the tiny bubbles found in sparkling wine.
Wine 5: This wine does not mention cherry flavors, but it is "smooth and creamy" with fruit notes like Mandarin orange and peach.

## Case 46

Request: "Can you help me find a sweet Spanish wine from Spain for dessert that is not too heavy, but tastes like flowers and coffee, because we are having a spicy curry?"

The 5 wines:
Wine 1: Metate Hill Vineyards 2009 Graciano (Calaveras County). Graciano, US, $36. Tasting note: "This is quite a nice find: an excellent wine from a rare Spanish grape variety. The aromas are fascinating, like ripe black cherry and red roses. The flavors are fresh, concentrated, grapy and jammy, but the wine stays dry and well balanced. Already six years old, it's not at all tired-tasting."
Wine 2: Alto Moncayo 2006 Garnacha (Campo de Borja). Garnacha, Spain, $49. Tasting note: "One of the biggest wines you'll find from Spain. It starts with brawny, malty aromas of ultraripe berries, leather and earthy warmth. The palate is searing, with baked pie flavors, chocolate and heat. Finishes with even more licorice and mint, and at 16% this is one chewy red wine. Not for fans of elegant, lighter-framed reds. Only 600 cases made."
Wine 3: Quinta do Portal 2009 Tinta Roriz (Douro). Tinta Roriz, Portugal, $45. Tasting note: "Think Spanish Tempranillo, and this wine makes perfect sense. With violet aromas, it is soft, elegant with perfumed red berry fruits, wood and a dry core of tannins."
Wine 4: Dante Robere NV Paradiso Red (California). Red Blend, US, $38. Tasting note: "This wine is big and beefy, full bodied and packed with meaty, spicy, cedary aromas and flavors that are well matched to its bold structure. Made from Spanish grape varieties, it has a fun bold flavor profile, good and grippy tannins and very good balance for a wine this powerful."
Wine 5: Colli di Castelfranci 2012 Falango  (Falanghina del Sannio). Falanghina, Italy, $15. Tasting note: "Here's a bright, linear wine that opens with alluring floral aromas that recall Spanish Broom and acacia, with just a whiff of beeswax. The juicy palate offers grapefruit, exotic fruit and pineapple flavors that are accented by energizing mineral notes."

Explanation:
Here is a breakdown of the selected wines based on your specific preferences for floral and coffee notes to pair with your spicy curry.
Wine 1: This wine features "red roses" aromas, though it is a dry wine rather than a sweet one, meaning it lacks the sugary taste often found in dessert wines.
Wine 2: While this wine offers "chocolate" flavors that might remind you of coffee, it is a very heavy, full-bodied wine rather than a light one, and it is not sweet.
Wine 3: This wine offers "violet aromas" and is soft and elegant, though it is a dry wine with tannins—which are compounds that create a drying sensation in the mouth—rather than a sweet dessert wine.
Wine 4: This is a powerful, full-bodied wine with spicy aromas, but it does not contain floral or coffee notes and is not a sweet dessert wine.
Wine 5: This wine features "alluring floral aromas" and is a bright, light-bodied choice, though it does not taste like coffee and is not a sweet dessert wine.

## Case 47

Request: "I need a bottle of rosé from France as a gift for my boss. Do you have something nice?"

The 5 wines:
Wine 1: Vranken NV Demoiselle Tête de Cuvée Rosé  (Champagne). Champagne Blend, France, $87. Tasting note: "A rosé Champagne with aromas and flavors of cherries and strawberries blended with dry spices, like cinnamon. This would make a festive apéritif this holiday season."
Wine 2: La Valentina 2008 Cerasuolo Rosato  (Montepulciano d'Abruzzo Cerasuolo). Rosé, Italy, price unknown. Tasting note: "Here's a clean and well-balanced rosé with a fresh bouquet of fruity and floral aromas, followed by a crisp, tonic mouthfeel. This is exactly the kind of wine that is appropriate to serve at outdoor picnics or with friends at lunch. Very nice."
Wine 3: Valentin Leflaive NV Brut Rosé  (Champagne). Champagne Blend, France, $79. Tasting note: "A joint venture between Champagne de Sousa and Burgundy's Olivier Leflaive, this rosé is deliciously bright with red fruit. It has a weighty, vinous character with just an edge of tannin to give it extra richness. Hints of toastiness and fine acidity cut through its fruit core. Drink now."
Wine 4: Cameron Hughes 2010 Lot 256 Rosé (Napa Valley). Rosé, US, $12. Tasting note: "Just what you want in a rosé, at a good price. It's a robust wine, dryish and spicy, with a creamy mouthfeel framing pleasant raspberry, cherry, prosciutto and vanilla flavors."
Wine 5: La Vieille Ferme 2013 Rosé (Ventoux). Rosé, France, $9. Tasting note: "One of the most commonly seen French rosés in the U.S., La Vieille Ferme's 2013 delivers a mouthful of bold red fruit, plenty of weight on the palate and a pleasant but quick finish. Drink up."

Explanation:
Here are five wine options to consider for your gift, keeping in mind that some are from France and others are not.
Wine 1: This French Champagne is a great gift because it is "a rosé Champagne with aromas" of cherries and strawberries, which is a sparkling wine made in the Champagne region.
Wine 2: While this is an Italian wine rather than French, it offers "a fresh bouquet of fruity" aromas, with bouquet referring to the complex scent of the wine.
Wine 3: This French option is "deliciously bright with red fruit" and features a vinous character, which simply means it has a strong, wine-like quality.
Wine 4: This is a wine from the US rather than France, but it provides "a creamy mouthfeel" and pleasant flavors, with mouthfeel describing how the wine physically feels in your mouth.
Wine 5: This French wine is a popular choice that "delivers a mouthful of bold" red fruit, though the note does not mention if it is sweet or dry.

## Case 48

Request: "Do you have a sweet dessert wine that tastes like flowers?"

The 5 wines:
Wine 1: Mt. Konocti Winery 2016 Un Doux Baiser Late Harvest Muscat Canelli (Clear Lake). Muscat Canelli, US, $28. Tasting note: "This beauty of a sweet wine has a perfume like jasmine and honeysuckle blossoms and flavors like Anjou pears and lychees. It's very ripe, succulent and almost thick on the palate, but far from simply syrupy. The exotic flavors expand with each sip, and linger a long time on the finish."
Wine 2: Quady 2014 Elysium Black Muscat (California). Black Muscat, US, $22. Tasting note: "An amazingly sweet and rich wine, this has a floral aroma and great concentration. It offers layers of flavor like dried fruit, honey and boysenberry syrup, with good acidity for balance. This makes a fabulous dessert by itself and is sweet enough to conquer almost any other confection."
Wine 3: Limnos Wines 2007 Muscat de Limnos Muscat of Alexandria (Limnos). Muscat of Alexandria, Greece, $15. Tasting note: "This dessert wine offers rich aromas of spice, flowers and burnt orange/citrus, followed by opulent waves of honey, flowers and butterscotch. Pretty and a good pairing with cakes, fruit and cheeses."
Wine 4: La Storia by Trentadue 2009 Estate Petite Sirah (Alexander Valley). Petite Sirah, US, $25. Tasting note: "A little too sweet and soft. Tastes almost like a melted chocolate, red cherry and anise dessert. The finish is hot, too, making this wine pretty rustic. But it sure is delicious."
Wine 5: Smasne Cellars 2010 Upland Vineyard Morio Muskat (Snipes Mountain). Morio Muskat, US, $16. Tasting note: "Sweetly floral, this concentrated and penetrating wine, from some special old-vine plantings on Snipes Mountain, smells and tastes like fancy perfume in a wine bottle. Though not sweet, it could certainly be served as a dessert wine, given its exotic character."

Explanation:
These five dessert wines offer a variety of floral profiles that match your interest in sweet, aromatic flavors.
Wine 1: This sweet wine is a great choice because it has a "perfume like jasmine and honeysuckle" and a succulent, thick texture on the palate, which refers to how the wine feels in your mouth.
Wine 2: This is an amazingly sweet option that features a "floral aroma" and rich, concentrated flavors that make it a perfect dessert on its own.
Wine 3: This sweet wine provides "rich aromas of spice, flowers" and opulent, or luxurious, waves of honey and butterscotch.
Wine 4: While this wine is sweet and soft, it does not mention floral notes, instead tasting like chocolate and red cherry with a hot finish, which describes the burning sensation caused by high alcohol.
Wine 5: This wine is "sweetly floral" and has such an exotic character that it smells and tastes like fancy perfume, though the note clarifies it is not actually sweet.

## Case 49

Request: "Can you help me find a light sparkling wine that tastes like honey?"

The 5 wines:
Wine 1: Domaine des Baumard NV Bulles d'Or Sparkling (Vin Pétillant). Sparkling Blend, France, price unknown. Tasting note: "A lightly sparkling wine, this is refreshing and softly sweet with notes of honey and delicate acidity. Because it is low alcohol, it makes a delicious apéritif or accompaniment to dessert."
Wine 2: Bodkin NV Extra Dry Cuvee Januariis Blanc de Sauvignon Blanc (Lake County). Sauvignon Blanc, US, $22. Tasting note: "A slightly different flavor spectrum makes this pale-colored, lean and crisp sparkling wine stand out. With notes of honeydew melon and cucumber, and great balance from juicy acidity, it tastes slightly sweet and as refreshing as those fruit descriptors would suggest."
Wine 3: Pizzolato NV Frederick Brut Chardonnay (Veneto). Chardonnay, Italy, $16. Tasting note: "Grassy, herbal notes add an interesting edge and characterize this luminous sparkling wine. It offers nice, tonic bubbling and focused aromas of lemon, lime and white flower. It tastes lush and crisp on the close with creamy foam and soft bubbles."
Wine 4: Château Jolys 2009 Cuvée Jean  (Jurançon). Petit Manseng, France, $18. Tasting note: "Honey flavored wine, packed with botrytis and also with intense acidity. That makes the wine light, dancing, while also showing richness. It is all so light, delicate, so delicious."
Wine 5: Coastal Ridge 2010 Riesling (California). Riesling, US, $9. Tasting note: "If you like your white wines fruity and sweet, this one's for you. It has pretty flavors of peaches, honey and spices."

Explanation:
Here are five sparkling wine options that feature various flavor profiles and sweetness levels for you to explore.
Wine 1: This wine is a great match because it is "softly sweet with notes of honey" and is a vin pétillant, which is a French term for a lightly sparkling wine.
Wine 2: While this wine does not feature honey, it is a "lean and crisp sparkling wine" that tastes slightly sweet, meaning it has a small amount of residual sugar.
Wine 3: This wine does not mention honey, but it offers "nice, tonic bubbling" and a creamy foam, which refers to the pleasant texture created by the carbonation.
Wine 4: This is a "honey flavored wine" that uses botrytis, a beneficial mold that concentrates the sugars and flavors in the grapes to create a rich taste.
Wine 5: This wine features "pretty flavors of peaches, honey" and spices, though please note that it is a still wine rather than a sparkling one.

## Case 50

Request: "Hi, I want a really popular red wine for a barbecue that has a strong, heavy taste with a little bit of sweetness and plum fruit flavours, and I'd love to try something new today."

The 5 wines:
Wine 1: Madroña 2004 Malbec (El Dorado). Malbec, US, $27. Tasting note: "Here's a nice, smooth-drinking red wine that's rich enough to serve with your best fare. The balance is nice, with crisp acids and tannins framing cherry, red currant and mocha flavors. Try this medium-bodied wine as an alternative to Cabernet or Merlot."
Wine 2: Casa Santos Lima 2016 Bonavita Red (Lisboa). Portuguese Red, Portugal, $10. Tasting note: "This wine has a lively, open and fruity side that promises plenty of good barbecues. Red fruits and acidity lie easily together. Drink now."
Wine 3: Bowtie 2010 Showtime Red (California). Red Blend, US, $14. Tasting note: "This is a useful red wine for everyday drinking. Full-bodied and spicy, it offers plenty of berry, plum sauce and toasted wood flavors."
Wine 4: Poças 2014 Coroa d'Ouro Red (Douro). Portuguese Red, Portugal, $12. Tasting note: "This simple, fruity, red-berry-flavored wine has bright acidity along with soft tannins. It's a great barbecue style of wine, fruity and ready to go with grilled meat."
Wine 5: Sojourn 2009 Vineyard Georges III Cabernet Sauvignon (Rutherford). Cabernet Sauvignon, US, $95. Tasting note: "This will impress red wine lovers with its sheer deliciousness. It offers waves of blackberry and blueberry jam, dark chocolate, anise and cedar wood flavors, leading to a long, spicy finish. It's a bit soft, which might limit ageability, but it is a lovely wine to drink over the next few years."

Explanation:
Here are five popular red wine options that could be great for your barbecue.
Wine 1: This wine is "rich enough to serve" with your meal, though the note does not mention plum flavors or sweetness, and it is medium-bodied, meaning it has a moderate weight on your palate.
Wine 2: This wine has a "lively, open and fruity" character that is perfect for a barbecue, although the note does not specifically mention plum flavors or sweetness.
Wine 3: This full-bodied wine, which feels heavy in the mouth, features "plum sauce and toasted wood" flavors that match your request, though it does not mention sweetness.
Wine 4: This is a "great barbecue style" of wine with soft tannins, which are the compounds that provide structure and a drying sensation, though it does not mention plum flavors or sweetness.
Wine 5: This wine offers "waves of blackberry and blueberry" jam flavors that provide a sense of sweetness, though it does not mention plum flavors.

