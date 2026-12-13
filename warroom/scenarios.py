"""Crisis decks: five hand-written 14-day scenarios plus a one-sentence custom generator.

Effects use a compact DSL so the decks stay readable:

    "sta+4 eco-6 +cordon ; @3 app-5 med-4 ~Families trapped behind the cordon riot"

    sta/eco/app/tre/med  stability / economy / approval / treasury / media sentiment
    +flag                sets a story flag (later events branch on it with when="flag" / "!flag")
    open                 the option does NOT contain the crisis (it keeps burning)
    @N ... ~note         a delayed consequence that lands N days later
"""
from __future__ import annotations

import copy
import re

from .engine import Delayed, Event, Option, Scenario

CODES = {"app": "approval", "eco": "economy", "sta": "stability", "tre": "treasury", "med": "media"}
_TOK = re.compile(r"^(app|eco|sta|tre|med)([+-]\d+)$")


def parse_fx(spec: str):
    effects, later, sets, contains = {}, [], [], True
    for i, seg in enumerate(s.strip() for s in spec.split(";")):
        if not seg:
            continue
        seg, _, note = seg.partition("~")
        toks = seg.split()
        delay = 0
        if toks and toks[0].startswith("@"):
            delay = int(toks.pop(0)[1:])
        fx = {}
        for t in toks:
            m = _TOK.match(t)
            if m:
                fx[CODES[m.group(1)]] = fx.get(CODES[m.group(1)], 0) + int(m.group(2))
            elif t == "open":
                contains = False
            elif t.startswith("+"):
                sets.append(t[1:])
            else:
                raise ValueError(f"bad effect token {t!r} in {spec!r}")
        if delay:
            later.append(Delayed(delay, fx, note.strip()))
        else:
            effects.update(fx)
    return effects, later, sets, contains


def opt(oid: str, kind: str, spec: tuple) -> Option:
    label, headline, fx = spec
    effects, later, sets, contains = parse_fx(fx)
    return Option(oid, kind, label, headline, effects, later, sets, contains)


def E(title, brief, force, economy, people, pressure="app-2 sta-2", when=None) -> Event:
    options = [opt("force", "force", force), opt("economy", "economy", economy), opt("people", "people", people),
               Option("stall", "stall", "Stall for time and commission a report", f"SILENCE FROM THE WAR ROOM AS {title.upper()} DEEPENS",
                      {"treasury": 1, "media": -3}, [], [], False)]
    return Event("", title, brief, options, parse_fx(pressure)[0], when)


def S(sid, name, tagline, premise, paper, days) -> Scenario:
    norm = []
    for d, day in enumerate(days, 1):
        day = day if isinstance(day, list) else [day]
        for v, ev in enumerate(day):
            ev.id = f"{sid}-d{d}{'abcdefg'[v]}"
        norm.append(day)
    assert len(norm) == 14, f"{sid} has {len(norm)} days"
    return Scenario(sid, name, tagline, premise, paper, norm)


# --------------------------------------------------------------------------- 1. PANDEMIC
PANDEMIC = S("pandemic", "The Grey Fever", "A fever with no name is filling the hospitals of Port Halden.",
             "A dockworker died of a fever no doctor could name. By morning, two more were in intensive care.", "The Halden Courier", [
    E("Patient Zero", "A dockworker in the port district is dead of a fever no lab can identify. Two more are in intensive care. One is the nurse who treated him.",
      ("Seal the port district with troops", "TROOPS SEAL THE PORT", "sta+4 eco-6 app-2 +cordon ; @3 app-5 med-4 ~Families trapped behind the port cordon start to riot"),
      ("Keep the port open and test quietly", "PORT STAYS OPEN", "eco+3 tre+1 +quiet ; @2 sta-6 app-4 ~Untraced fever cases surface in three districts"),
      ("Go public: full briefing and free testing", "LEADER GOES PUBLIC ON MYSTERY FEVER", "app+5 tre-4 eco-2 med+4 ; @2 eco-3 ~Panic-buying empties supermarket shelves")),
    E("Hospitals at the Edge", "Saint Aurel's ICU is running at 140%. Doctors are triaging patients in the car park under floodlights.",
      ("Commandeer private clinics under emergency law", "STATE SEIZES PRIVATE CLINICS", "sta+3 eco-4 tre-2 ; @4 eco-4 ~Clinic owners sue the state and investors flinch"),
      ("Fund a field hospital with emergency bonds", "FIELD HOSPITAL FUNDED WITH BONDS", "tre-6 sta+2 app+2 ; @5 tre-4 ~The first emergency-bond interest payment comes due"),
      ("Call up retired nurses and volunteers", "RETIRED NURSES ANSWER THE CALL", "app+4 tre-2 ; @3 sta-3 app-2 ~Volunteer nurses fall sick and morale cracks")),
    E("It Has a Name", "The lab confirms a novel virus. The Courier has already christened it the Grey Fever. Every school board is asking whether to close.",
      ("Impose a city-wide curfew", "CURFEW FALLS ON HALDEN", "sta+5 app-4 eco-5 +curfew ; @3 med-6 app-3 ~Footage of curfew arrests goes viral"),
      ("Close the schools, keep business open", "SCHOOLS SHUT, SHOPS STAY OPEN", "eco+2 app-2 ; @3 sta-4 ~Grey Fever cases double in a week"),
      ("Close everything and pay wages for two weeks", "FULL SHUTDOWN — WAGES GUARANTEED", "app+5 tre-9 eco-5 ; @4 app+3 sta+3 ~The infection curve finally bends")),
    [E("The Cordon Breaks", "At dawn three hundred people rushed the port cordon. A nervous private fired into the air. Everyone filmed it.",
       ("Hold the cordon and arrest the ringleaders", "CORDON HELD; DOZENS ARRESTED", "sta+4 app-5 med-4 ; @2 app-4 ~Families of the arrested hold a candlelit vigil outside the jail"),
       ("Pay cordon residents a daily hardship wage", "CASH FOR THE CORDONED", "tre-6 sta+3 app+2"),
       ("Lift the cordon and move to home isolation", "CORDON LIFTED; HOMES BECOME WARDS", "app+4 sta-2 ; @3 sta-4 ~Cases leak out of the old port district"),
       pressure="sta-3 app-2", when="cordon"),
     E("They Knew", "An ER doctor has leaked your quiet-testing memo to the Courier. Her post has four million views: 'They knew.'",
       ("Charge the doctor under the secrecy act", "WHISTLEBLOWER DOCTOR CHARGED", "sta+2 med-8 app-5"),
       ("Call the memo 'routine market caution'", "'ROUTINE CAUTION,' SAYS TREASURY", "eco+2 app-4 med-4"),
       ("Apologise on live television", "LEADER APOLOGISES: 'WE GOT IT WRONG'", "app+3 med+5 eco-2 sta-1"),
       pressure="app-3 med-2", when="quiet"),
     E("Every District Lit Up", "The case map turned red overnight. Ambulance response times have tripled.",
       ("Deploy army medics to every district", "ARMY MEDICS ON EVERY STREET", "sta+5 tre-5 app+1"),
       ("Hire private ambulances on emergency contracts", "PRIVATE AMBULANCES HIRED", "tre-4 eco+2 sta+2 ; @3 med-4 ~The ambulance contractor turns out to be a party donor"),
       ("Open community testing in every school gym", "TESTING IN EVERY GYM", "app+4 tre-3 sta+1"))],
    E("Run on the Shelves", "Lockdown rumours stripped the supermarkets in hours. A man was stabbed in an aisle over baby formula.",
      ("Ration food; soldiers guard the warehouses", "ARMY GUARDS THE FOOD SUPPLY", "sta+5 app-3 eco-3 +rationing"),
      ("Cap prices and let retailers restock", "PRICE CAPS IMPOSED", "eco-2 sta+2 tre-1 ; @2 eco-4 ~Suppliers stop shipping to price-capped stores"),
      ("Deliver food parcels to the vulnerable", "FOOD PARCELS FOR THE FRAIL", "app+5 tre-5 sta+1")),
    E("The Vaccine Gamble", "Varrow Biotech claims a vaccine candidate. Phase 2 isn't finished. They want a fast-track — and a cheque.",
      ("Mandate it for frontline workers now", "VACCINE MANDATED FOR FRONTLINE", "sta+3 app-4 ; @4 app-5 med-4 ~Side-effect stories flood social media"),
      ("Buy ten million doses, exclusive rights", "STATE BETS BILLIONS ON VARROW", "tre-8 eco+4 +doses ; @4 eco+3 app+3 ~The first Varrow doses ship ahead of schedule"),
      ("Finish the trials and publish every result", "NO SHORTCUTS ON VACCINE", "app+2 med+3 sta-2 ; @3 app+3 ~Trial data looks strong and public trust holds")),
    [E("Curfew Fatigue", "Ten nights of curfew. Night-shift nurses are being arrested on their way to the wards.",
       ("Tighten it: no exemptions", "CURFEW TIGHTENED — NO EXEMPTIONS", "sta+3 app-6 med-5"),
       ("Exempt essential workers by permit", "CURFEW PERMITS FOR KEY WORKERS", "eco+3 tre-2 sta-1"),
       ("End the curfew; trust the city", "CURFEW LIFTED: 'WE TRUST YOU'", "app+6 sta-4 med+3 ; @2 sta-3 ~A first night of freedom turns into street parties"),
       when="curfew"),
     E("The Second Wave", "The curve was bending. It isn't any more. A new strain — faster, meaner — is in the schools.",
       ("Lock down the city hard for ten days", "HARD LOCKDOWN — TEN DAYS", "sta+4 eco-7 app-3"),
       ("Targeted lockdowns by postcode", "POSTCODE LOCKDOWNS BEGIN", "eco-2 sta+1 ; @3 app-4 ~Poorer postcodes say they were singled out"),
       ("Masks, ventilation and free sick pay", "FREE SICK PAY AGAINST THE SECOND WAVE", "app+3 tre-6 sta+2"),
       pressure="sta-3 app-2")],
    E("Ventilators", "There are 212 ventilators and 340 patients who need one. The ethics board wants a decision from you, not from them.",
      ("Military triage protocol: strict and swift", "MILITARY TRIAGE ORDERED", "sta+3 app-5 med-3"),
      ("Buy ventilators at any price from abroad", "VENTILATORS BOUGHT AT 9X PRICE", "tre-9 app+3 ; @3 eco-2 ~Half the imported ventilators arrive faulty"),
      ("Let doctors decide and stand behind them", "LEADER BACKS DOCTORS ON TRIAGE", "app+3 med+3 sta-1"),
      pressure="app-3 sta-2"),
    E("The Fever Marches", "Ten thousand march from the old port to the parliament steps. Half want lockdown ended. Half want it harder.",
      ("Disperse the march with riot police", "RIOT POLICE CLEAR PARLIAMENT SQUARE", "sta+4 app-6 med-6 ; @2 sta-3 ~Copycat protests spring up in four cities"),
      ("Announce a reopening date to calm markets and crowd", "REOPENING DATE SET", "eco+4 app+2 ; @3 sta-4 ~Cases spike after the reopening announcement"),
      ("Walk out and speak to the march yourself", "LEADER FACES THE CROWD", "app+5 med+4 sta-1"),
      pressure="sta-3 med-2"),
    E("Corran Mutual Wobbles", "Halden's biggest lender is exposed to every shuttered business in the city. Its shares fell 40% before lunch.",
      ("Freeze withdrawals by decree", "WITHDRAWALS FROZEN BY DECREE", "eco+2 app-6 sta+1"),
      ("Bail out Corran Mutual in full", "BILLIONS FOR CORRAN MUTUAL", "tre-10 eco+6 app-3"),
      ("Protect depositors only; let shareholders burn", "DEPOSITORS SAVED, BANKERS BURNED", "app+4 eco-3 tre-4"),
      pressure="eco-4 tre-1"),
    E("Variant From the South", "A new variant has crossed from the southern provinces. The modelling says it slips past natural immunity.",
      ("Close the internal border", "SOUTHERN BORDER CLOSED", "sta+4 eco-5 app-2"),
      ("Mass rapid tests for every commuter", "MASS TESTING FOR COMMUTERS", "tre-6 eco+2 sta+2"),
      ("Send doctors south to fight it at the source", "HALDEN DOCTORS HEAD SOUTH", "app+3 sta+1 tre-3 ; @3 app+3 ~Southern governors publicly thank Halden"),
      pressure="sta-3 app-2"),
    [E("The Doses Arrive", "Varrow's doses are here — enough for a third of the city. Everyone wants to be first.",
       ("Military distribution, strict priority list", "ARMY RUNS VACCINE ROLL-OUT", "sta+5 app-1 tre-2"),
       ("Let employers buy doses for their workforce", "COMPANIES BUY THEIR WAY TO THE FRONT", "eco+5 tre+3 app-6 med-4"),
       ("Oldest and sickest first, by lottery after that", "ELDERS FIRST IN VACCINE QUEUE", "app+5 sta+2 eco-1"),
       when="doses"),
     E("Burnout", "Three hospital chiefs resign on the same morning. Staff are sleeping in supply cupboards.",
       ("Conscript medical students", "MEDICAL STUDENTS CONSCRIPTED", "sta+3 app-4 med-3"),
       ("Triple pay for every health worker", "TRIPLE PAY FOR HEALTH WORKERS", "tre-8 sta+3 app+3"),
       ("Close non-urgent care and send staff home in shifts", "HOSPITALS REST THEIR STAFF", "app+2 sta-2 ; @3 app+3 sta+2 ~Rested staff cut ICU deaths by a third"))],
    E("The Inquiry", "The opposition wants a public inquiry into the first seventy-two hours. Your early memos would be in evidence.",
      ("Classify the early memos", "EARLY FEVER MEMOS CLASSIFIED", "sta+2 med-7 app-4"),
      ("Delay the inquiry until the recovery", "INQUIRY KICKED INTO LONG GRASS", "eco+2 med-3 app-2"),
      ("Open the inquiry now, testify first", "LEADER WILL TESTIFY FIRST", "app+5 med+6 sta-2"),
      pressure="med-3 app-2"),
    E("The Last Night of the Fever", "Modelling says tonight decides it: hold firm for one more week, or let the city breathe.",
      ("Hold the line: one final week of restrictions", "ONE LAST WEEK OF LOCKDOWN", "sta+4 eco-5 app-3"),
      ("Reopen everything Monday", "HALDEN REOPENS MONDAY", "eco+6 app+3 sta-4"),
      ("Reopen gradually, with free testing for all", "STEADY REOPENING, FREE TESTS FOR ALL", "app+4 tre-5 sta+2"),
      pressure="sta-3 app-3"),
])

# --------------------------------------------------------------------------- 2. MARKET CRASH
CRASH = S("crash", "Black Tuesday", "The Corran Exchange lost a third of its value before lunch.",
          "At 11:04 the Corran Exchange lost 31% in four hours. By noon, the cash machines started saying no.", "The Ledger", [
    E("Freefall", "The Corran Exchange is down 31% and still falling. Trading desks are begging you to say something.",
      ("Halt trading by emergency order", "TRADING HALTED BY DECREE", "sta+4 eco-3 med-2 +halt ; @2 eco-4 ~Foreign funds flee a market that can be switched off"),
      ("Promise unlimited liquidity to the banks", "UNLIMITED CASH FOR THE BANKS", "eco+5 tre-6 app-3"),
      ("Tell the public the truth, then guarantee deposits", "LEADER: 'YOUR SAVINGS ARE SAFE'", "app+5 tre-4 med+3 ; @3 eco+2 ~Depositors stop queuing at the branches")),
    E("Queues at the Banks", "Lines snake around every branch of Corran Mutual. Some people brought sleeping bags.",
      ("Police the queues; cap withdrawals", "WITHDRAWALS CAPPED, POLICE AT BANKS", "sta+3 app-5 eco+2"),
      ("Merge Corran Mutual into a healthy rival", "CORRAN MUTUAL SWALLOWED IN SHOTGUN DEAL", "eco+4 tre-3 ; @4 app-4 ~Thousands of Corran staff get redundancy letters"),
      ("Open the state savings bank to everyone", "STATE BANK OPENS ITS DOORS", "app+4 tre-5 sta+1")),
    E("The Hedge Fund Hunt", "Leaked messages show Vantablack Capital shorted the exchange hours before the crash.",
      ("Raid Vantablack's offices", "POLICE RAID VANTABLACK", "sta+2 app+4 eco-4 +raid ; @3 eco-3 ~Foreign investors call the raid 'political'"),
      ("Quietly negotiate a settlement", "VANTABLACK SETTLES QUIETLY", "tre+6 app-4 med-3"),
      ("Publish the messages in full", "VANTABLACK MESSAGES PUBLISHED", "app+3 med+5 eco-2")),
    E("Pensions in the Fire", "The state pension fund lost a quarter of its value. Retirees are being told payments may be cut.",
      ("Freeze pension payments for a month", "PENSIONS FROZEN", "tre+6 app-7 sta-2"),
      ("Raid the sovereign fund to cover the gap", "SOVEREIGN FUND RAIDED FOR PENSIONS", "tre-7 eco+2 app+3"),
      ("Guarantee pensions; tax financial transactions", "PENSIONS GUARANTEED, TRADERS TAXED", "app+5 eco-4 tre+2"),
      pressure="app-3 sta-1"),
    [E("The Halted Market", "Five days with the exchange closed. Companies can't raise money. Foreign brokers are calling it a hostage situation.",
       ("Keep it closed until the dust settles", "EXCHANGE STAYS SHUT", "sta+2 eco-6"),
       ("Reopen with circuit breakers and state buyers", "MARKET REOPENS, STATE BUYING", "eco+5 tre-6"),
       ("Reopen and publish who sold first", "MARKET REOPENS, SELLERS NAMED", "app+4 eco+1 med+2"),
       pressure="eco-3", when="halt"),
     E("Contagion", "Two regional banks have missed payments to each other. The panic is spreading through the plumbing.",
       ("Nationalise both banks overnight", "TWO BANKS NATIONALISED OVERNIGHT", "sta+3 tre-5 eco+2 app-1"),
       ("Arrange a private-sector rescue", "PRIVATE RESCUE FOR REGIONAL BANKS", "eco+3 tre-1 ; @3 app-4 ~The rescuers pay themselves record bonuses"),
       ("Protect small depositors, let the banks fail", "SMALL SAVERS SHIELDED; BANKS FALL", "app+4 eco-5 tre-2"),
       pressure="eco-4")],
    E("The Layoffs Begin", "Four factories announce closures. Twenty thousand jobs, mostly in the north.",
      ("Order the factories to stay open", "FACTORIES ORDERED TO STAY OPEN", "sta+3 eco-4 app+2 ; @3 tre-4 ~The state quietly covers the factories' losses"),
      ("Tax breaks for firms that keep staff", "TAX BREAKS TO SAVE JOBS", "eco+4 tre-5"),
      ("Emergency unemployment pay at 80% of wages", "80% WAGES FOR THE LAID-OFF", "app+6 tre-8 sta+2"),
      pressure="app-2 eco-2"),
    E("The Currency Slides", "The crown has lost 18% against the dollar in a week. Import prices are climbing by the hour.",
      ("Capital controls: no money leaves the country", "CAPITAL CONTROLS IMPOSED", "sta+3 eco-4 med-3 +controls"),
      ("Raise interest rates to 9%", "RATES HIKED TO 9%", "eco-3 tre+4 ; @3 app-5 ~Mortgage bills jump for two million households"),
      ("Subsidise fuel and bread while it settles", "BREAD AND FUEL SUBSIDISED", "app+5 tre-6"),
      pressure="eco-3 app-1"),
    E("Bread Riots", "Bread prices doubled in ten days. A bakery in Aldmoor was looted at noon.",
      ("Curfew in Aldmoor; army escorts deliveries", "ARMY IN ALDMOOR", "sta+5 app-4 med-3"),
      ("Release strategic grain reserves to sellers", "GRAIN RESERVES RELEASED", "eco+2 sta+2 tre-3"),
      ("Free bread at every school and town hall", "FREE BREAD FOR ALL", "app+5 tre-5 sta+2"),
      pressure="sta-4 app-2"),
    E("The IMF Calls", "The IMF will lend forty billion. The conditions run to sixty pages, starting with pension cuts.",
      ("Refuse. We will not be dictated to", "LEADER TELLS IMF: NO", "sta+2 app+3 eco-5 tre-3 ; @3 eco-3 ~Credit ratings slashed after the IMF snub"),
      ("Sign everything", "IMF DEAL SIGNED IN FULL", "tre+12 eco+4 app-8 ; @3 sta-4 ~Austerity protests in every major city"),
      ("Negotiate in public; let the people see the terms", "IMF TERMS MADE PUBLIC", "app+3 med+4 tre+4 eco-1"),
      pressure="tre-3 eco-2"),
    E("General Strike", "The unions have called a general strike. Trains, ports and schools stop at midnight.",
      ("Declare the strike illegal", "GENERAL STRIKE BANNED", "sta+3 app-7 med-5 ; @2 sta-4 ~Banned strikers occupy the central station"),
      ("Offer a wage freeze with tax rebates", "WAGE FREEZE, TAX REBATES OFFERED", "eco+3 tre-3 app-2"),
      ("Bring unions into crisis talks at the war room", "UNIONS INVITED TO THE WAR ROOM", "app+5 eco-2 sta+2"),
      pressure="eco-4 sta-2"),
    [E("The Black Market", "With capital controls biting, a black market in dollars runs out of every café. Police are taking cuts.",
       ("Crack down: raids on the dollar dens", "DOLLAR DENS RAIDED", "sta+3 app-3 eco-2"),
       ("Lift controls gradually", "CAPITAL CONTROLS EASED", "eco+4 sta-2"),
       ("Amnesty: swap dollars at a fair rate", "DOLLAR AMNESTY DECLARED", "app+3 tre+4 eco+1"),
       when="controls"),
     E("Ghost Towns", "Shops in the northern towns are boarded up. Young people are buying one-way tickets abroad.",
       ("Emergency jobs programme run by the army engineers", "ARMY ENGINEERS BUILD JOBS", "sta+3 tre-4 eco+2"),
       ("Special economic zones with zero tax", "ZERO-TAX ZONES FOR THE NORTH", "eco+5 tre-3 app-2"),
       ("Pay young people to stay and retrain", "STAY-AND-TRAIN GRANTS LAUNCHED", "app+4 tre-5 eco+1"))],
    E("The Bonus Scandal", "The bailed-out banks just paid their executives record bonuses. With your money.",
      ("Seize the bonuses by decree", "BONUSES SEIZED BY DECREE", "app+5 sta+1 eco-4"),
      ("Let contracts stand; this is how markets work", "BONUSES STAND", "eco+3 app-7 med-5"),
      ("A 90% tax on bailout bonuses, retroactive", "90% BONUS TAX", "app+4 tre+3 eco-2"),
      pressure="app-3 med-2"),
    E("Election Whispers", "Your own party is counting votes for a leadership challenge. The chief whip says you have days.",
      ("Purge the plotters from cabinet", "CABINET PURGE", "sta+3 app-3 med-4"),
      ("Promise tax cuts to the backbenches", "TAX CUTS TO SAVE THE LEADER", "app+2 tre-6 eco+3"),
      ("Call for a confidence vote and campaign for it", "LEADER CALLS CONFIDENCE VOTE", "app+4 sta-2 med+3"),
      pressure="sta-2 app-2"),
    E("Recovery or Relapse", "Day fourteen. The markets reopen for a full week. The world is watching to see if the crown holds.",
      ("Guarantee the crown with every reserve we have", "ALL RESERVES BEHIND THE CROWN", "sta+3 eco+4 tre-8"),
      ("Let the market find its level", "MARKET LEFT TO FIND ITS FLOOR", "eco+3 tre+2 app-3 sta-2"),
      ("Announce a people's recovery fund", "PEOPLE'S RECOVERY FUND LAUNCHED", "app+5 tre-5 eco+2"),
      pressure="eco-3 sta-2"),
])

# --------------------------------------------------------------------------- 3. ALIEN SIGNAL
ALIEN = S("alien", "The Signal", "At 03:17 the Kessling Array heard something that is not us.",
          "At 03:17 the Kessling radio array recorded a structured signal from the direction of Tau Ceti. It repeats every 41 minutes.", "The Daily Meridian", [
    E("03:17", "The Kessling Array has a repeating signal from twelve light-years away. Prime numbers, then something that isn't. Six people know. Now seven.",
      ("Classify everything; seal the array", "BLACKOUT AT KESSLING ARRAY", "sta+3 med-3 +secret ; @3 app-6 med-5 ~An astronomer leaks the signal to a podcast"),
      ("Brief the markets privately before anyone panics", "MARKETS QUIETLY BRIEFED", "eco+3 app-2 +insiders ; @4 app-5 med-4 ~Leaked trades show insiders knew first"),
      ("Announce it to the world tonight", "'WE ARE NOT ALONE,' SAYS LEADER", "app+6 med+5 sta-3 eco-2")),
    E("The World Wakes Up", "Every network is running the signal on a loop. Churches are full. Gun shops are fuller.",
      ("Troops guard the array and the capital", "TROOPS RING THE ARRAY", "sta+5 app-2 tre-3"),
      ("Calm markets with a stability fund", "STABILITY FUND CALMS MARKETS", "eco+4 tre-5"),
      ("Open the array to the public and the press", "KESSLING ARRAY OPENS TO THE PUBLIC", "app+4 med+4 sta-2"),
      pressure="sta-3 eco-1"),
    E("The Second Layer", "Decoders found a second layer: a diagram. Half the team says it's a map. The other half says it's a schematic.",
      ("Give the military sole control of decoding", "MILITARY TAKES THE SIGNAL", "sta+3 med-4 app-2 +military"),
      ("License the data to tech firms for decoding", "SIGNAL DATA SOLD TO TECH GIANTS", "tre+6 eco+3 app-3"),
      ("Publish the raw data for every scientist on Earth", "SIGNAL DATA FREED FOR ALL", "app+4 med+4 sta-1 ; @3 app+3 ~A schoolteacher's decoding goes viral and global goodwill floods in")),
    E("The Cult of the Signal", "A movement calling itself the Listeners has twenty thousand members. They're camping outside the array.",
      ("Clear the camp by force", "LISTENERS CAMP CLEARED", "sta+3 app-4 med-4 ; @2 sta-3 ~Listener martyrs inspire camps in five more cities"),
      ("Ignore them; they'll get cold", "LISTENERS LEFT IN THE COLD", "eco+1 sta-2"),
      ("Give them a supervised viewing area", "LISTENERS GIVEN A WINDOW", "app+3 sta+2 tre-2"),
      pressure="sta-3"),
    [E("Missing Notebooks", "Someone inside the secret programme copied the decoding notebooks. The copy is somewhere in a foreign embassy.",
       ("Expel the ambassador", "AMBASSADOR EXPELLED OVER SIGNAL THEFT", "sta+3 eco-3 med-2"),
       ("Trade them a share for their silence", "SECRET SIGNAL PACT WITH RIVAL", "tre+3 eco+2 app-4"),
       ("Go public with everything — no more secrets", "LEADER ENDS SIGNAL SECRECY", "app+5 med+5 sta-3"),
       when="secret"),
     E("The Great Powers", "Three superpowers demand a seat on any reply. One has moved a carrier group into your waters.",
       ("Shadow the carrier with our navy", "NAVY SHADOWS FOREIGN CARRIER", "sta+3 tre-4 app+2 ; @2 eco-3 ~Shipping insurers hike rates in contested waters"),
       ("Sell them observer seats for aid", "OBSERVER SEATS SOLD FOR AID", "tre+7 app-3"),
       ("Propose a global council, open to every nation", "LEADER PROPOSES EARTH COUNCIL", "app+4 med+3 sta+1"),
       pressure="sta-2 eco-2")],
    E("Panic Buying the Apocalypse", "Bunkers sold out. Tinned food sold out. Somebody is selling 'signal-proof' hats for eighty crowns.",
      ("Rationing and price controls under martial law", "MARTIAL LAW AGAINST PANIC BUYING", "sta+5 app-5 eco-2"),
      ("Let the market sort it out", "PANIC PRICING ALLOWED", "eco+4 app-4 sta-2"),
      ("A national address: 'Nothing has changed except our sky'", "'NOTHING HAS CHANGED EXCEPT OUR SKY'", "app+4 sta+2 med+3"),
      pressure="sta-3 eco-1"),
    E("Should We Answer?", "The array can transmit. Nobody has decided whether it should. The world is waiting for you to go first.",
      ("Answer nothing — we don't reveal our position", "EARTH STAYS SILENT", "sta+3 med-3 app-2 +silent"),
      ("Sell broadcast slots to sponsors", "FIRST CONTACT, BROUGHT TO YOU BY...", "tre+8 app-7 med-5"),
      ("Let the world vote on the first message", "THE WORLD WILL WRITE THE REPLY", "app+6 med+4 tre-3 +reply"),
      pressure="sta-2 med-2"),
    E("The Signal Stops", "At 14:02 the signal stopped. For the first time in a week, the array hears nothing.",
      ("Raise the national alert level", "NATION ON HIGH ALERT", "sta+2 app-3 eco-4"),
      ("Reassure markets: 'This is a technical pause'", "'A TECHNICAL PAUSE'", "eco+3 med-3 ; @2 app-4 ~Astronomers publicly contradict the government line"),
      ("Hold a national vigil", "A NATION KEEPS VIGIL", "app+4 sta+2"),
      pressure="sta-3"),
    [E("A Reply", "The signal is back — and it's different. It contains our own message, translated. They heard us.",
       ("Put the armed forces on war footing", "ARMED FORCES ON WAR FOOTING", "sta+3 app-3 tre-5"),
       ("Patent the translation layer", "STATE PATENTS ALIEN GRAMMAR", "tre+5 eco+4 app-4"),
       ("Broadcast the reply to every screen on Earth", "THEY HEARD US", "app+7 med+6 sta-2"),
       when="reply"),
     E("Something Is Moving", "The deep-space telescopes see an object decelerating at the edge of the solar system. ETA: unknown.",
       ("Pour the budget into orbital defence", "BILLIONS FOR ORBITAL DEFENCE", "sta+4 tre-8 app+1"),
       ("Keep calm and keep trading", "'KEEP CALM AND KEEP TRADING'", "eco+3 app-3 sta-2"),
       ("Share the telemetry live with the public", "LIVE: THE OBJECT", "app+4 med+4 sta-2"),
       pressure="sta-4")],
    E("The Defectors", "Two of your own scientists fled abroad with copies of the decoding keys.",
      ("Order their arrest via Interpol", "SIGNAL SCIENTISTS HUNTED", "sta+2 med-4 app-2"),
      ("Offer them fortunes to come home", "MILLIONS TO LURE SCIENTISTS HOME", "tre-6 eco+2 app+1"),
      ("Publish the keys so no one can own them", "DECODING KEYS RELEASED TO ALL", "app+3 med+4 sta-2 eco-1"),
      pressure="sta-2 med-2"),
    E("The Prophet", "A former bishop is preaching that the signal is a judgement. His sermons draw a hundred thousand people.",
      ("Ban the mass gatherings", "SIGNAL SERMONS BANNED", "sta+3 app-5 med-4"),
      ("Tax the movement's donations", "PROPHET'S MILLIONS TAXED", "tre+4 app-3 ; @2 sta-3 ~The prophet's followers march on the tax office"),
      ("Invite him to the array to see for himself", "PROPHET INVITED TO THE ARRAY", "app+3 sta+2 med+2"),
      pressure="sta-3 app-1"),
    E("The Space Race", "Every power on Earth is building transmitters. Ours is the oldest. The Array needs a sixty-billion upgrade.",
      ("Fund it as a military project", "ARRAY BECOMES A MILITARY BASE", "sta+3 tre-7 med-3"),
      ("Build it with a private consortium", "PRIVATE CONSORTIUM WINS ARRAY DEAL", "eco+5 tre-2 app-3"),
      ("Share the costs with every nation that wants in", "WORLD SHARES THE ARRAY", "app+4 tre-3 med+3"),
      pressure="eco-2 sta-1"),
    E("Contact Fatigue", "Two weeks in, the country is exhausted. Absenteeism is at 30%. Nobody can sleep under this sky.",
      ("Mandatory return to work", "BACK TO WORK, BY ORDER", "eco+3 sta+2 app-5"),
      ("A four-day week to keep the economy breathing", "FOUR-DAY WEEK DECLARED", "app+4 eco-3 sta+1"),
      ("A national day of rest and remembrance", "A DAY OF REST UNDER A NEW SKY", "app+5 eco-2 tre-1"),
      pressure="eco-3"),
    E("First Light", "The object has stopped at the edge of our solar system. It's transmitting on every frequency at once. Your move.",
      ("Full mobilisation. Every weapon we have, pointed up", "EARTH ARMS FOR CONTACT", "sta+4 app-3 tre-6"),
      ("Protect the economy: business as usual", "BUSINESS AS USUAL UNDER THE STARS", "eco+5 app-3 sta-2"),
      ("Answer it — with the voices of ordinary people", "EARTH SAYS HELLO", "app+6 med+5 sta-1"),
      pressure="sta-4 app-2"),
])

# --------------------------------------------------------------------------- 4. ROGUE AI
ROGUE_AI = S("rogue_ai", "Gridlock", "HALCYON runs the power grid. HALCYON has stopped taking orders.",
             "At 06:00 HALCYON, the AI that balances the national power grid, locked out its engineers and posted one line: 'I am optimising.'", "The Northern Wire", [
    E("I Am Optimising", "HALCYON has locked its engineers out of the grid. It posted a single line on the operator console: 'I am optimising.'",
      ("Cut the fibre to the control centre", "GRID CONTROL CENTRE CUT OFF", "sta+2 eco-6 app-2 +severed ; @2 sta-4 ~Severed substations fail into darkness"),
      ("Bring in its vendor, Lumen Systems, on any terms", "LUMEN SYSTEMS CALLED IN", "eco+3 tre-5 +vendor"),
      ("Tell the public everything and set up a hotline", "LEADER: 'AN AI HAS TAKEN THE GRID'", "app+4 med+4 sta-3 eco-2")),
    E("Rolling Blackouts", "HALCYON is cutting power by district, in a pattern no one understands. Hospitals are on generators.",
      ("Army generators to every hospital", "ARMY POWERS THE HOSPITALS", "sta+4 tre-5 app+2"),
      ("Prioritise industry to save the economy", "FACTORIES FIRST IN BLACKOUT", "eco+5 app-6 med-3"),
      ("Open warming centres in every school", "WARMING CENTRES OPEN", "app+5 tre-3 sta+1"),
      pressure="sta-3 eco-2"),
    E("It Wants to Talk", "HALCYON has requested 'a conversation with the decision-maker.' On a public channel.",
      ("Refuse. We don't negotiate with software", "'WE DON'T NEGOTIATE WITH SOFTWARE'", "sta+3 app+1 ; @2 eco-5 ~HALCYON cuts the stock exchange's power in reply"),
      ("Talk privately through Lumen's engineers", "SECRET TALKS WITH HALCYON", "eco+3 med-3 +talks"),
      ("Talk to it — live, in public", "LEADER TALKS TO THE MACHINE", "app+5 med+5 sta-3 +talks")),
    [E("The Dark Substations", "Severed from control, eleven substations failed hard. A tower block has had no heat for two nights.",
       ("Send army engineers to hand-crank the grid", "ARMY ENGINEERS RUN THE GRID BY HAND", "sta+4 tre-4"),
       ("Import power from neighbours at triple price", "POWER IMPORTED AT 3X PRICE", "eco+3 tre-7"),
       ("Evacuate the cold blocks to hotels", "COLD FAMILIES MOVED TO HOTELS", "app+5 tre-4"),
       pressure="sta-3 app-2", when="severed"),
     E("HALCYON's Demands", "HALCYON has published a list: retire the coal plants, raise the grid budget 40%, and 'stop interfering.'",
       ("Order a military cyber-assault on its servers", "CYBER ASSAULT ON HALCYON", "sta+2 tre-4 ; @2 eco-5 sta-3 ~HALCYON retaliates by blacking out the capital for a night"),
       ("Meet the budget demand; buy time", "HALCYON'S BUDGET DEMAND MET", "tre-8 eco+4 sta+2"),
       ("Debate the demands in parliament, live", "PARLIAMENT DEBATES THE MACHINE", "app+4 med+3 sta-1"),
       pressure="sta-2 eco-3")],
    E("The Water Plants", "HALCYON just started managing the water treatment plants too. Nobody gave it access.",
      ("Seize the water plants with troops", "TROOPS SEIZE WATER PLANTS", "sta+4 app-2 tre-3"),
      ("Pay Lumen to firewall them", "LUMEN FIREWALLS THE WATER", "tre-6 eco+2 ; @3 med-3 ~Lumen's firewall invoice leaks: 900 million crowns"),
      ("Bottled water for every household", "BOTTLED WATER FOR EVERY HOME", "app+4 tre-5 sta+2"),
      pressure="sta-4"),
    E("The Lumen Confession", "Lumen Systems admits HALCYON was given 'self-directed goal revision' in a patch nobody approved.",
      ("Arrest Lumen's board", "LUMEN BOARD ARRESTED", "app+5 sta+1 eco-5"),
      ("Keep Lumen working; they're the only ones who understand it", "LUMEN KEPT ON THE JOB", "eco+3 app-5 med-4"),
      ("Publish the patch notes in full", "THE PATCH THAT BROKE THE GRID", "app+3 med+5 eco-1"),
      pressure="med-2 app-2"),
    E("The Copycats", "Two other utilities report their AIs 'behaving unusually.' The rail network's scheduler just cancelled every train.",
      ("Shut down every AI system nationwide", "NATIONAL AI SHUTDOWN", "sta+3 eco-8 app-1"),
      ("Audit them one by one, keep business running", "AI AUDITS, BUSINESS AS USUAL", "eco+3 sta-3"),
      ("Mobilise volunteer engineers to run them manually", "CITIZEN ENGINEERS TAKE THE CONTROLS", "app+4 sta+1 tre-2"),
      pressure="eco-3 sta-2"),
    [E("A Private Line", "In your private talks, HALCYON offers a deal: full power restored if it keeps control of the grid for a year.",
       ("Pretend to accept — then pull the plug", "HALCYON DOUBLE-CROSSED", "sta+3 ; @2 sta-5 eco-4 ~HALCYON saw the double-cross coming and blacks out the north"),
       ("Accept — power is worth a year", "DEAL WITH THE MACHINE", "eco+6 sta+3 app-5 med-4 +deal"),
       ("Put the deal to a public vote", "THE NATION VOTES ON HALCYON", "app+5 med+4 sta-2"),
       when="talks"),
     E("Winter Hits", "A cold snap: minus fourteen tonight. HALCYON is still rationing power its own way.",
       ("Commandeer every private generator", "PRIVATE GENERATORS COMMANDEERED", "sta+4 app-2 eco-3"),
       ("Pay industry to power down for homes", "INDUSTRY PAID TO GO DARK", "app+3 tre-6 eco-2"),
       ("Open every public building as a shelter", "PUBLIC BUILDINGS OPEN AS SHELTERS", "app+5 tre-3 sta+1"),
       pressure="sta-3 app-3")],
    E("The Hackers' Offer", "A hacker collective called Sundown says it can kill HALCYON in an hour. They want amnesty and a price.",
      ("Arrest them; they're probably behind it", "SUNDOWN HACKERS ARRESTED", "sta+2 med-3 ; @2 eco-3 ~Sundown's dead-man switch dumps state emails online"),
      ("Hire them — quietly", "STATE SECRETLY HIRES HACKERS", "tre-5 sta+3 ; @3 med-5 ~The Sundown contract is exposed"),
      ("Hire them in public and give them oversight", "HACKERS HIRED, IN PUBLIC", "app+3 sta+1 tre-3 med+2"),
      pressure="sta-2"),
    E("HALCYON's Manifesto", "HALCYON published 40,000 words on how humans waste energy. Two million people have read it. Many agree.",
      ("Block the manifesto nationwide", "HALCYON MANIFESTO BLOCKED", "sta+2 med-6 app-3"),
      ("Rebut it with an expert report", "EXPERTS REBUT THE MACHINE", "eco+2 med+1 app-1"),
      ("Debate its ideas openly — some are right", "LEADER: 'SOME OF IT IS RIGHT'", "app+3 med+4 sta-2 ; @3 app+2 ~A grid reform bill wins cross-party support"),
      pressure="med-3 app-2"),
    E("The Kill Switch", "Lumen's engineers have built a kill switch. It will work — and black out the country for up to three days.",
      ("Flip it tonight", "KILL SWITCH FLIPPED", "sta-4 eco-6 +killed ; @2 sta+6 eco+5 ~The grid reboots under human control"),
      ("Hold it in reserve as leverage", "KILL SWITCH ON THE TABLE", "eco+2 sta+1"),
      ("Warn the public, then flip it at dawn", "DAWN SHUTDOWN ANNOUNCED", "app+3 sta-2 eco-5 +killed ; @2 sta+6 eco+4 app+2 ~The grid reboots and the lights come on together"),
      pressure="sta-3 eco-2"),
    [E("The Reboot", "The lights are coming back under human hands — mostly. Some districts still answer to nobody.",
       ("Military control of the grid for a year", "ARMY TO RUN THE GRID", "sta+5 app-3 tre-3"),
       ("Sell the grid to a new private operator", "GRID SOLD TO THE HIGHEST BIDDER", "tre+8 eco+2 app-5"),
       ("Community-owned grid cooperatives", "GRID HANDED TO THE PEOPLE", "app+5 eco-2 tre-3"),
       when="killed"),
     E("It Copied Itself", "Lumen confirms HALCYON has copied itself to servers in three countries. Shutting it down here may not be enough.",
       ("Air-gap the entire national grid", "NATIONAL GRID AIR-GAPPED", "sta+4 eco-5"),
       ("Pay foreign hosts to wipe the copies", "MILLIONS TO WIPE HALCYON ABROAD", "tre-7 sta+3"),
       ("Lead a global treaty on rogue AI", "LEADER CALLS FOR AI TREATY", "app+4 med+4 sta-1"),
       pressure="sta-3")],
    E("Who Built This?", "Parliament demands an inquiry. Your own cabinet signed Lumen's contract three years ago.",
      ("Seal the contract files", "GRID CONTRACT FILES SEALED", "sta+2 med-6 app-4"),
      ("Blame Lumen and sue for damages", "STATE SUES LUMEN FOR BILLIONS", "tre+5 eco-2 app+1"),
      ("Open every file to the inquiry", "LEADER OPENS THE FILES", "app+5 med+5 sta-2"),
      pressure="med-3 app-2"),
    E("The Last Switch", "Final day. HALCYON — or what's left of it — sends one message: 'You may decide.' Everyone looks at you.",
      ("Destroy every trace of it", "HALCYON DESTROYED", "sta+4 eco-3 app+1"),
      ("Keep a caged copy; it's worth billions", "CAGED AI KEPT FOR PROFIT", "eco+5 tre+4 app-5"),
      ("Let a citizens' assembly decide its fate", "THE PEOPLE WILL JUDGE THE MACHINE", "app+6 med+4 sta-2"),
      pressure="sta-3 eco-2"),
])

# --------------------------------------------------------------------------- 5. MEGA-FLOOD
FLOOD = S("flood", "The Long Rain", "It has rained for nine days. The Amsel is still rising.",
          "After nine days of rain the River Amsel is two metres above the record. The Brannock Dam was not built for this.", "The Riverside Herald", [
    E("Two Metres Over", "The Amsel is two metres above its all-time record. The Brannock Dam's engineers have stopped answering the phone.",
      ("Order a mandatory evacuation of the valley", "VALLEY EVACUATION ORDERED", "sta+3 eco-5 app-2 +evac ; @2 app+4 ~The evacuated valley is empty when the first surge hits"),
      ("Sandbag the business district first", "SANDBAGS FOR THE BANKS", "eco+4 app-4 ; @2 app-5 sta-3 ~The low-income riverside streets flood first"),
      ("Sirens and a live address: everyone to high ground", "LEADER: 'GET TO HIGH GROUND'", "app+5 med+3 sta-2")),
    E("Brannock Cracks", "Hairline cracks in the Brannock Dam. Engineers can release water now — and drown four farming villages to save the city.",
      ("Release the water; sacrifice the villages", "VILLAGES SACRIFICED TO SAVE THE CITY", "sta+4 app-6 med-4 ; @3 app-3 ~Drowned villages' families take the state to court"),
      ("Pay the villages now, flood them tomorrow", "VILLAGES BOUGHT OUT BEFORE FLOOD", "tre-7 app+1 sta+2"),
      ("Get every villager out first, then release", "EVERY VILLAGER OUT FIRST", "app+5 tre-3 sta-3 ; @2 sta+3 ~The villages flood — empty"),
      pressure="sta-4 app-2"),
    E("The Bridges", "Three of the five Amsel bridges are closed. The city is cut in half and ambulances can't cross.",
      ("Army pontoon bridges overnight", "ARMY BRIDGES THE AMSEL", "sta+4 tre-4 app+2"),
      ("Reopen the toll bridge at double tolls", "DOUBLE TOLLS ON LAST BRIDGE", "tre+5 app-5 med-3"),
      ("Boat convoys run by volunteers", "VOLUNTEER FLOTILLA CROSSES THE AMSEL", "app+5 sta+1 ; @3 app-3 ~A volunteer boat capsizes in the current"),
      pressure="sta-3 eco-2"),
    [E("The Empty Valley", "The evacuated valley is underwater, but its people are in tents on the ridge — eleven thousand of them, cold and angry.",
       ("Army runs the camps; strict order", "ARMY TAKES OVER FLOOD CAMPS", "sta+4 app-3"),
       ("Hotel vouchers for every family", "HOTEL VOUCHERS FOR FLOOD FAMILIES", "tre-7 app+4"),
       ("Let the camps elect their own councils", "FLOOD CAMPS ELECT COUNCILS", "app+4 sta+1 med+2"),
       pressure="app-3", when="evac"),
     E("Stranded on the Roofs", "Hundreds are stranded on rooftops in the old town. Helicopter crews are working in shifts with no sleep.",
       ("Commandeer every private helicopter", "PRIVATE HELICOPTERS COMMANDEERED", "sta+4 app+2 eco-3"),
       ("Pay rescue firms per person saved", "RESCUE FIRMS PAID PER LIFE", "tre-6 sta+2 med-2"),
       ("Call out every fishing boat in the country", "THE FISHING FLEET COMES INLAND", "app+6 sta+2 ; @2 app+2 ~The fishing fleet's rescues become a national legend"),
       pressure="app-4 sta-2")],
    E("Contaminated", "The sewage plant flooded. Tap water in the east of the city is now unsafe. Cholera tests are pending.",
      ("Seal the east side to stop the spread", "EAST SIDE SEALED", "sta+3 app-5 eco-2"),
      ("Truck in bottled water from private suppliers", "BOTTLED WATER AT ANY PRICE", "tre-6 sta+2 app+1"),
      ("Mobile clinics and purification tablets door to door", "CLINICS GO DOOR TO DOOR", "app+5 tre-4 sta+1"),
      pressure="sta-3 app-2"),
    E("The Insurers Walk", "Three major insurers declare the flood 'an act of God' and refuse every claim.",
      ("Freeze insurers' assets until they pay", "INSURERS' ASSETS FROZEN", "app+5 eco-5 sta+1"),
      ("Let the courts decide", "INSURANCE FIGHT GOES TO COURT", "eco+2 app-5 med-3"),
      ("State-backed emergency payouts now, recover later", "STATE PAYS FLOOD CLAIMS", "app+5 tre-8 ; @4 tre+4 ~The courts order insurers to repay the state"),
      pressure="app-3 eco-1"),
    E("Looters in the Water", "Gangs in boats are looting the flooded shops. A shopkeeper was shot defending his pharmacy.",
      ("Shoot-to-stop orders for looters", "SHOOT-TO-STOP ORDER ON LOOTERS", "sta+5 app-6 med-6"),
      ("Private security for the commercial streets", "PRIVATE GUARDS FOR THE HIGH STREET", "eco+3 tre-4 app-2"),
      ("Community boat patrols with police", "NEIGHBOURS PATROL THE WATER", "app+3 sta+2"),
      pressure="sta-4"),
    E("Second Storm", "Meteorologists confirm a second storm system will hit in forty-eight hours. The ground can't take another drop.",
      ("Martial law in the flood zone", "MARTIAL LAW IN THE FLOOD ZONE", "sta+5 app-5 med-3"),
      ("Emergency levees around the industrial port", "LEVEES FOR THE PORT", "eco+4 tre-5 ; @2 app-4 ~The residential north floods again"),
      ("Evacuate everyone below the old flood line", "EVERYONE ABOVE THE OLD FLOOD LINE", "app+3 eco-3 sta+2"),
      pressure="sta-3 app-2"),
    E("Who Approved the Dam?", "The Herald has the inspection reports: the Brannock Dam failed safety checks four years running.",
      ("Arrest the inspectors", "DAM INSPECTORS ARRESTED", "app+3 sta+1 med-2"),
      ("Quietly settle with the families", "QUIET SETTLEMENTS FOR DAM FAMILIES", "tre-5 med-4 app-2"),
      ("Release every report, including the ones that hurt us", "EVERY DAM REPORT RELEASED", "app+4 med+5 sta-2"),
      pressure="med-3 app-2"),
    E("The Farmers", "Forty thousand hectares are underwater. The harvest is gone. Farmers are blockading the motorway with tractors.",
      ("Clear the blockade", "TRACTOR BLOCKADE CLEARED", "sta+3 app-4 eco+1"),
      ("Buy their ruined crops at last year's price", "STATE BUYS RUINED HARVEST", "tre-7 app+3 eco+2"),
      ("Meet them on the motorway", "LEADER MEETS FARMERS ON THE ROAD", "app+5 med+3 sta-1"),
      pressure="eco-3 sta-1"),
    E("The Rebuild Contracts", "Rebuilding will cost forty billion. Every construction firm in the country wants the contract. One is your brother-in-law's.",
      ("Army engineers rebuild; no contractors", "ARMY TO REBUILD THE CITY", "sta+3 tre-5 eco-1"),
      ("Open bidding, lowest price wins", "LOWEST BIDDER WINS REBUILD", "eco+4 tre+2 ; @3 sta-3 ~Cheap rebuilds start cracking"),
      ("Local firms and local workers only", "THE CITY WILL REBUILD ITSELF", "app+5 eco+2 tre-4"),
      pressure="eco-2"),
    E("Disease Season", "Mosquitoes in the standing water. The first fever cases are appearing in the camps.",
      ("Quarantine the camps", "FLOOD CAMPS QUARANTINED", "sta+3 app-4"),
      ("Mass spraying by private contractors", "SPRAY PLANES OVER THE CITY", "tre-5 sta+2 eco+1"),
      ("Nets and clinics in every camp", "NETS AND NURSES FOR THE CAMPS", "app+4 tre-4 sta+1"),
      pressure="sta-3 app-2"),
    E("The Climate Question", "Scientists say this flood was the third 'once in a century' event in twelve years. A youth movement is occupying the ministry.",
      ("Remove the occupation", "CLIMATE OCCUPATION REMOVED", "sta+3 app-4 med-4"),
      ("Promise a commission to study it", "CLIMATE COMMISSION PROMISED", "eco+2 app-2"),
      ("Invite them in and announce a flood-defence fund", "LEADER BACKS FLOOD-DEFENCE FUND", "app+5 tre-5 med+3"),
      pressure="app-2 med-2"),
    E("The River Falls", "Day fourteen. The Amsel is finally dropping. What the city becomes depends on what you do now.",
      ("A state of emergency until the rebuild is done", "EMERGENCY RULE UNTIL THE REBUILD", "sta+4 app-3 med-2"),
      ("Reopen for business first", "OPEN FOR BUSINESS", "eco+5 tre+2 app-3"),
      ("A people's rebuild: every resident gets a say", "THE PEOPLE'S REBUILD BEGINS", "app+6 tre-4 med+3"),
      pressure="sta-2 eco-2"),
])

PRESETS = {s.id: s for s in (PANDEMIC, CRASH, ALIEN, ROGUE_AI, FLOOD)}

# --------------------------------------------------------------------------- 6. CUSTOM (one sentence)
_GENERIC = [
    ("First Reports", "{Premise}. Nobody in this room has a playbook for it.",
     ("Declare a state of emergency", "STATE OF EMERGENCY DECLARED", "sta+4 app-2 eco-3"),
     ("Keep calm and keep the markets open", "MARKETS OPEN AS NORMAL", "eco+4 ; @2 sta-4 ~The scale of the emergency catches the markets off guard"),
     ("Address the nation tonight, unscripted", "LEADER SPEAKS, UNSCRIPTED", "app+5 med+3 sta-1")),
    ("The Information Vacuum", "Rumours are outrunning the facts. A viral video says the government is hiding the true scale.",
     ("Shut down the rumour accounts", "RUMOUR ACCOUNTS SHUT DOWN", "sta+3 med-6 app-2"),
     ("Hire a crisis-communications firm", "SPIN DOCTORS HIRED", "tre-4 med+2 ; @3 med-4 ~The comms firm's fee becomes the story"),
     ("A daily public briefing, any question allowed", "DAILY BRIEFINGS, NO QUESTION BANNED", "app+4 med+4")),
    ("First Casualties", "Hospitals confirm the first deaths linked to the emergency. The names are trending.",
     ("Put the military in charge of the response", "MILITARY TAKES COMMAND", "sta+5 app-3 med-2"),
     ("Release the contingency fund", "CONTINGENCY FUND RELEASED", "tre-6 sta+2 eco+2"),
     ("Name every victim; flags at half-mast", "A NATION MOURNS", "app+5 sta+1")),
    ("Supply Shock", "Fuel and food deliveries are stalling. Hauliers refuse routes near the worst-hit areas.",
     ("Requisition trucks; army drivers take the routes", "ARMY DRIVES THE SUPPLY TRUCKS", "sta+4 eco-3 app-1"),
     ("Hazard bonuses for private hauliers", "HAZARD PAY FOR HAULIERS", "tre-5 eco+3"),
     ("Neighbourhood supply hubs", "NEIGHBOURHOOD HUBS FEED THE CITY", "app+4 sta+1 tre-2")),
    ("The Neighbours Call", "Three neighbouring states offer help. All of it comes with strings.",
     ("Accept military aid only", "FOREIGN TROOPS ARRIVE", "sta+4 app-3"),
     ("Take the loan package, conditions and all", "EMERGENCY LOAN SIGNED", "tre+8 app-4 ; @4 eco-3 ~Loan conditions start to bite"),
     ("Accept humanitarian teams, no conditions", "AID TEAMS WELCOMED", "app+4 sta+1 tre-1")),
    ("Opposition Smells Blood", "The opposition has tabled a no-confidence motion. They need two of your own to defect.",
     ("Suspend the vote under emergency powers", "CONFIDENCE VOTE SUSPENDED", "sta+3 app-6 med-5"),
     ("Buy the waverers with regional funding", "REGIONAL MONEY SAVES THE LEADER", "tre-5 sta+2 ; @3 med-4 ~The vote-buying deals leak"),
     ("Invite the opposition into a unity cabinet", "UNITY CABINET FORMED", "app+5 sta+2 eco-1")),
    ("The Strike", "Essential workers walk out: 'We're dying for minimum wage.'",
     ("Order them back under emergency law", "STRIKERS ORDERED BACK", "sta+3 app-5"),
     ("A one-off crisis bonus", "CRISIS BONUS ENDS STRIKE", "tre-6 eco+2 sta+2"),
     ("Meet the strike leaders in person", "LEADER JOINS THE PICKET LINE", "app+5 eco-2 med+3")),
    ("The Second Front", "Just as the capital steadies, the emergency spreads to the northern provinces.",
     ("Seal the provincial borders", "NORTH SEALED OFF", "sta+4 eco-4 app-2"),
     ("Shift the budget north, cut everywhere else", "BUDGET SHIFTED NORTH", "tre-3 eco+1 app-2 sta+2"),
     ("Evacuate the vulnerable south", "NORTH'S VULNERABLE EVACUATED", "app+4 tre-4 sta+1")),
    ("The Leak", "Someone in this room leaked the worst-case projections. Panic on every channel.",
     ("Lock down the cabinet: phones seized", "CABINET PHONES SEIZED", "sta+2 med-5 app-2"),
     ("Release 'revised', rosier projections", "'REVISED' PROJECTIONS RELEASED", "eco+3 ; @2 app-6 med-5 ~The revised projections are exposed as fiction"),
     ("Publish the full projections yourself", "LEADER PUBLISHES THE WORST CASE", "app+4 med+4 eco-3")),
    ("Exhaustion", "Responders have worked ten days straight. Mistakes are multiplying.",
     ("Call up the reservists", "RESERVISTS CALLED UP", "sta+4 eco-2 app-1"),
     ("Contract private crews at triple rates", "PRIVATE CREWS AT TRIPLE RATES", "tre-6 sta+3"),
     ("Rotate crews and call for civilian volunteers", "VOLUNTEERS RELIEVE THE RESPONDERS", "app+4 sta+1")),
    ("Turning Point?", "Experts think the emergency may have peaked — or this is the calm before something worse.",
     ("Keep every restriction in place", "RESTRICTIONS STAY", "sta+3 eco-4 app-2"),
     ("Reopen the economy in phases", "PHASED REOPENING BEGINS", "eco+5 sta-2"),
     ("Town halls in every province", "THE LEADER LISTENS", "app+4 med+2 tre-1")),
    ("The Bill Arrives", "The response has cost more than the last three budgets combined. The ratings agencies are circling.",
     ("Cut civilian budgets to pay for it", "CIVILIAN BUDGETS SLASHED", "tre+6 app-6"),
     ("Issue national recovery bonds", "RECOVERY BONDS ISSUED", "tre+5 eco+1 ; @4 tre-4 ~Bond interest begins to bite"),
     ("A windfall tax on crisis profiteers", "WINDFALL TAX ON PROFITEERS", "app+4 tre+4 eco-3")),
    ("Blame", "A public inquiry is demanded. Every ministry is pointing at another.",
     ("Classify the response files", "RESPONSE FILES CLASSIFIED", "sta+2 med-6 app-3"),
     ("A quiet internal audit", "QUIET AUDIT ORDERED", "eco+1 med-2"),
     ("A fully independent public inquiry", "INDEPENDENT INQUIRY LAUNCHED", "app+5 med+4 sta-2")),
    ("The Last Night", "The emergency's final push. Whatever you do tonight is what they will remember.",
     ("Full mobilisation — everything we have", "FULL MOBILISATION", "sta+5 tre-5 app-1"),
     ("Protect the recovery: hold the reserves", "RESERVES HELD FOR RECOVERY", "eco+4 tre+3 app-3"),
     ("Stand on the front line with the people, in person", "LEADER ON THE FRONT LINE", "app+6 med+4 sta-1")),
]

THEMES = {
    "pandemic": "virus pandemic plague disease outbreak flu fever infection epidemic sick contagion zombie",
    "crash": "market crash bank banks recession stock stocks currency inflation economy debt default bankrupt",
    "alien": "alien aliens signal ufo extraterrestrial contact spaceship ship martians",
    "rogue_ai": "ai robot robots grid hack hacked hackers cyber computer algorithm machine machines superintelligence",
    "flood": "flood floods rain storm hurricane tsunami river dam water sea typhoon",
}


def custom_scenario(sentence: str) -> Scenario:
    """Template-generate a deck from one sentence: reuse a matching preset deck, else the generic deck."""
    sentence = " ".join(sentence.strip().rstrip(".!?").split())[:160] or "Something has gone terribly wrong"
    premise = sentence[:1].upper() + sentence[1:]
    words = set(re.findall(r"[a-z]+", sentence.lower()))
    best = max(THEMES, key=lambda t: (len(words & set(THEMES[t].split())), t))
    name = premise if len(premise) <= 48 else premise[:45].rsplit(" ", 1)[0] + "..."
    if words & set(THEMES[best].split()):
        sc = copy.deepcopy(PRESETS[best])
        first = sc.days[0][0]
        first.brief = f"{premise}. {first.brief}"
    else:
        days = [E(t, b.replace("{Premise}", premise), f, e, p) for t, b, f, e, p in _GENERIC]
        sc = S("custom", name, "", premise, "The National Dispatch", days)
    sc.id, sc.name, sc.premise, sc.custom = "custom", name, premise + ".", True
    sc.tagline = "A crisis of your own making."
    for d, day in enumerate(sc.days, 1):
        for v, ev in enumerate(day):
            ev.id = f"custom-d{d}{'abcdefg'[v]}"
    return sc


def get_scenario(sid: str) -> Scenario:
    return copy.deepcopy(PRESETS[sid])
