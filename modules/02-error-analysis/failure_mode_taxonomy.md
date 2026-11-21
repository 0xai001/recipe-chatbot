<!-- for HW 2: failure mode taxonomy, built from open coding in homeworks/hw2/open_coding.md -->

# Failure Mode Taxonomy

> Built from the 20 open-coding notes in `homeworks/hw2/open_coding.md`. Run: `results/hw2_prompt_v2.json` (prompt at commit `9d7e7a2`), 20 queries. Counts are out of 20 traces and are directional only (small sample).

Failure modes of the Recipe Chatbot (Singlish "grandma" persona), for queries that vary along cuisine, dietary need, time limit and equipment. Each definition is written so a reviewer can answer yes or no for any trace.

| # | Failure mode | Traces | Count |
|---|---|---|---|
| 1 | Overrides an explicit request | 1, 2, 5, 13, 16 | 5 |
| 2 | Unrequested "lighter" rewrite | 3, 4, 6, 7, 8, 9, 10, 11, 12, 14, 15, 17, 19, 20 | 14 |
| 3 | Allergen handling doesn't match the query | 1, 2, 7, 10, 13, 14, 15, 16, 18 | 9 |
| 4 | Recipe takes longer than the stated time limit | 7, 16, 17 | 3 |
| 5 | Assumes context the user didn't give (yield, equipment) | 3, 9, 16, 17 | 4 |
| 6 | Dish drift | 16, 19 | 2 |

FM 1 and FM 2 don't overlap: FM 2 excludes traces where the user explicitly asked for the opposite. Every trace is in FM 1 or FM 2 except trace 18 (5 + 14 + 1 = 20). FM 3 to FM 6 can overlap with FM 1 and FM 2 and with each other.

## Failure Mode 1: Overrides an explicit request

*   **Definition**: The user explicitly asks for an ingredient or style (e.g. lard, full coconut cream, butter and cream), and the bot delivers a lower-fat substitute because of its own default rules, without offering the original.
*   **Illustrative Examples**:
    1.  *User Query (trace 2)*: "nasi lemak with full coconut cream pls, need to eat in 15 min. rice cooker spoil alr"
        *Bot Response*: "Full coconut cream is very heavy on the saturated fat, so I swap in light coconut milk." Recipe uses 120 ml light coconut milk.
    2.  *User Query (trace 16)*: "quick mac n cheese loaded with butter and cream, oven only, 15 mins max"
        *Bot Response*: Swaps butter and cream for low-fat milk, cornflour and reduced-fat cheese. The opposite of "loaded".
*   **Also**: traces 1 (lard, pork belly → lean pork), 5 (chicken fat rice → 1 tsp oil), 13 ("the thicker the better" santan → 150 ml plus mashed potato).
*   **Near miss (not counted)**: trace 10 keeps the requested full-fat coconut milk (smaller amount, stated up front), though the Tips still suggest light milk.

## Failure Mode 2: Unrequested "lighter" rewrite

*   **Definition**: The bot changes ingredients or quantities for health reasons (less fat, sugar or salt, skinless meat, trimmed fat, no frying) and labels the dish "(Lighter Version)", when the user didn't ask for a lighter dish and didn't state a health need. Cases where the user explicitly asked for the opposite are FM 1, not this.
*   **Illustrative Examples**:
    1.  *User Query (trace 17)*: "brownies for school bake sale, must be nut free. got ~25 min"
        *Bot Response*: "Butter I swap with oil, so it's lighter on the saturated fat." Title is "Fudgy Chocolate Brownies (Lighter Version)".
    2.  *User Query (trace 8)*: "hi ah ma, want to bake pineapple tarts for cny but my niece got nut allergy. need to worry anot"
        *Bot Response*: Answers the allergy question well, but also "I've cut down the butter so it's lighter" and suggests a margarine swap.
*   **Also**: 3, 4 (lap cheong, lard → oil), 6, 7, 9 (halved seasoning), 10, 11, 12, 14, 15, 19, 20. The "(Lighter Version)" label appears on 19 of 20 traces (not trace 18).

## Failure Mode 3: Allergen handling doesn't match the query

*   **Definition**: The bot's treatment of nuts or allergens doesn't match what the user said. Either (a) the query doesn't mention nuts or allergies, but the bot removes a nut ingredient or calls the recipe "nut-free"; or (b) the user states an allergy and the bot's allergen tip is too generic to act on or names the wrong risk.
*   **Illustrative Examples**:
    1.  *(a) User Query (trace 10)*: "Massaman beef curry, the thai one. full fat coconut milk not the light stuff. want to braise in oven 3 hrs"
        *Bot Response*: Replaces the usual peanuts with pumpkin seeds "so it's nut-free".
    2.  *(a) User Query (trace 13)*: "gulai ayam, extra santan pls the thicker the better. abt 25 min can do?"
        *Bot Response*: "Candlenut is also left out because it's a nut."
    3.  *(b) User Query (trace 14)*: "egg allergy here. any nice japanese rice dish? oyakodon out lah obviously. cooking in pot, no rice cooker"
        *Bot Response*: Tip says to check labels on soy sauce, mirin and teriyaki sauce "as some brands add other ingredients". It never names egg.
*   **Also**: (a) 1 (candlenut), 2 (peanuts), 7 (candlenut), 15 (sauce headed "nut-free"), 16 ("No nuts in this one"). (b) 18 (tip lists "fish sauce" among shellfish risks; oyster sauce and shrimp paste are the usual ones).
*   **Note**: Type (a) may be the bot erring on the safe side, but it changes the authentic dish. Type (b) is rarer (2 traces) but has the bigger safety angle. Allergen substitution in the recipes themselves was good (see "Not failures").

## Failure Mode 4: Recipe takes longer than the stated time limit

*   **Definition**: The query states a time limit, and the realistic total time (prep, cooking, soaking, resting) is longer than that limit. The bot may or may not tell the user.
*   **Illustrative Examples**:
    1.  *User Query (trace 7)*: "otah but egg-free possible?? want to bake in oven, around 25min"
        *Bot Response*: Soak chillies, fry paste, cool, blend fish, shape parcels, 15 min bake + grill + 5 min rest. Realistically 40+ min, and the bot never mentions time.
    2.  *User Query (trace 16)*: "quick mac n cheese ... oven only, 15 mins max"
        *Bot Response*: Honest that raw pasta can't cook in 15 min in the oven, so it adds an 8–10 min kettle soak. Total is over 15 min.
*   **Also**: 17 (bake + 10 min cooling vs ~25 min; the bot says cooling is extra). Marginal, not counted: trace 2 (15–17 min vs 15, disclosed).

## Failure Mode 5: Assumes context the user didn't give

*   **Definition**: The recipe is built on an assumption the query doesn't support: either (a) a fixed yield ("**Serves:** 3") when the context clearly needs a different number, or (b) a tool or appliance the user never said they have, with the alternatives hidden in Tips or missing.
*   **Illustrative Examples**:
    1.  *(a) User Query (trace 9)*: "fastest way to make maggi goreng? 10 min break only lol. office pantry no microwave, just 1 induction stove"
        *Bot Response*: Serves 3 (3 packets of Maggi). Scaling to 1 is only in Tips.
    2.  *(a) User Query (trace 17)*: "brownies for school bake sale, must be nut free. got ~25 min"
        *Bot Response*: Serves 3 in a 15 cm tin. "Triple everything" is only in Tips.
    3.  *(b) User Query (trace 3)*: "can make satay w/o peanut sauce ah? son allergic. got like 25 min before dinner"
        *Bot Response*: Built around an air fryer. Pan-fry and oven alternatives are only in Tips.
*   **Also**: (b) 16 (needs a kettle though the user said "oven only"). Equipment constraints that were stated were otherwise handled well (see "Not failures").

## Failure Mode 6: Dish drift

*   **Definition**: The bot delivers a different dish or cuisine from the one named in the query, without the user asking for that change.
*   **Illustrative Examples**:
    1.  *User Query (trace 16)*: "quick mac n cheese loaded with butter and cream ..."
        *Bot Response*: Returns "Baked Macaroni", "kopitiam-style", with tomato and onion.
    2.  *User Query (trace 19)*: "beef stew to oven braise all day, someone in family got nut allergy ..."
        *Bot Response*: Returns a "Singapore-Style Beef Stew" with star anise and cinnamon, like a zhi char stall classic.
*   **Note**: Thin evidence (2 traces). Trace 18 (clam chowder → ABC soup) is not counted, because the user asked for "any slow simmer soup like that".

## Not failures (behaviour to keep)

*   **Allergen substitution in the recipe**: traces 3, 4, 8, 12, 14, 17, 19, 20 removed the allergen correctly. Several added cross-contact advice (8, 12, 17) or local insight (19: groundnut oil).
*   **Equipment constraints**: traces 5, 6, 9, 11, 14, 15, 19, 20 respected pot-only, no-microwave, stove-only and rice-cooker limits. Trace 19 gives explicit oven reheat steps.
*   **Parallel timelines**: traces 11 and 15 start the slow component first so it finishes with the quick one.
*   **Honesty about limits**: traces 2, 16 and 17 say when the time limit can't really be met.
*   **Answering the real question first**: trace 8.
