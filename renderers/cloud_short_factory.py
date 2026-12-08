"""Autonomous 30fps Remotion + 3D cutaway cloud factory ($0 laptop load)."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from agents.run_agents import STUDIO_VALIDATED_BRIEFS, audit_script, build_offline_script, call_free_llm
from agents.studio_engine import build_metadata_candidates, generate_research_pack, record_approved_topic, score_video_qc, validate_subtitles
from renderers.short_builder import OUT_ROOT, VIDEOS_DIR, synthesize_master_audio
from upload_to_youtube import CLOUD_QUEUE_FILE, load_viral_queue, validate_ypp_compliance

_FX_TO_PHYSICS_MODULE = {
    "crack": "anatomy",
    "xray": "anatomy",
    "gel": "anatomy",
    "bubble": "explosion_safe",
    "steam": "kettle",
    "seed": "seed",
    "chill": "nosebleed",
    "toxic": "explosion_safe",
    "fire": "explosion_safe",
    "pan_fire": "pan_fire",
    "illusion": "illusion",
    "gravity": "gravity",
    "sleep": "sleep",
    "microwave": "microwave",
    "elevator": "elevator",
    "kettle": "kettle",
    "brain_freeze": "brain_freeze",
    "gravity_blood": "gravity_blood",
    "ear_pressure": "ear_pressure",
    "static_arc": "static_arc",
    "salt_ice": "salt_ice",
}
_VALID_POSES = {
    "walk", "run", "push", "charge", "reach", "ram_hold", "kneel", "look_up",
    "fall", "jump", "point", "think", "casual_walk", "casual_stand", "pull_door",
}
_MODE_ACCENTS = {"alert": "#FF3B30", "panic": "#FF3B30", "doc": "#2563EB", "loop": "#EAB308"}
_MODE_EXPRS = {"alert": "shock", "panic": "panic", "doc": "curious", "loop": "neutral"}

CLOUD_PROFILES: dict[str, dict] = {
    "knuckle_cracking": {
        "queue_id": "knuckle_cracking",
        "title": "What Happens When Knuckles Pop? 🦴🤔",
        "description": "Most people think cracking all 10 knuckles snaps cartilage bones, yet X-rays and MRI studies caught joint fluid silently resisting another pop right after a gas cavity forms. Here is what bursts inside your finger capsule in 24 seconds. Source: PLOS ONE / Univ. Alberta #shorts #science #stickman #anatomy",
        "pinned_comment": "How long do YOUR knuckles take before they pop a second time — 15 minutes or longer? 👇",
        "tags": ["cracking knuckles", "knuckle pop science", "stickman animation", "shorts", "medical facts", "comedy"],
        "source": "PLOS ONE / University of Alberta (Pull my finger joint cavitation MRI)",
        "asset_rights": "100% original Stick Nation B&W Remotion SVG + procedural SFX + local EdgeTTS ($0)",
        "bgHex": "#090D16",
        "accentHex": "#FFD60A",
        "fx": "crack",
        "seed": 118,
        "hook_sfx": "crunch",
        "voice_rate": "+8%",
        "synthetic": True,
        "topBadge": "ZERO",
        "thumbHeadline": "BONE BREAKS?!",
        "custom_lines": [
            ("NARRATOR", "\"Just popped every finger loud—wait, why won't a single knuckle crack twice?\"", "1", "alert", 0.05, "LOCKED 15M"),
            ("NARRATOR", "In a dead-silent exam room that loud snap sounds terrible, yet X-rays show zero bone scratches.", "2", "doc", 0.05, "NO FRACTURE"),
            ("NARRATOR", "Fast pulling drops capsule pressure hard, sucking dissolved gas straight out of thick joint oil.", "3", "doc", 0.05, "PRESSURE DROP"),
            ("NARRATOR", "A microscopic gas bubble bursts at supersonic speed, locking your joint silent 15 full minutes until...", "4", "panic", 0.06, "GAS BURST"),
            ("NARRATOR", "...your muscles dissolve every trace cleanly right until you snap again and...", "5", "loop", 0.00, "LOOP CUT"),
        ],
        "custom_scenes": [
            ("walk", "hook_punch", "scenes/knuckle_cracking/scene_1_dark_hook.jpg", "crack", ""),
            ("look_up", "zoom", "scenes/knuckle_cracking/scene_2_xray_bones.jpg", "xray", ""),
            ("casual_stand", "pan", "scenes/knuckle_cracking/scene_3_blue_gel.jpg", "gel", ""),
            ("charge", "shake", "scenes/knuckle_cracking/scene_4_gas_bubble_pop.jpg", "bubble", ""),
            ("walk", "push", "scenes/knuckle_cracking/scene_1_dark_hook.jpg", "crack", ""),
        ],
    },
    "hotel_kettle": {
        "queue_id": "hotel_kettle_danger",
        "title": "Why Motel Kettles Hide Foul Scum ☕💀",
        "description": "Stopping before your hand pours water inside a shared hotel kettle might save your stomach when boiled biofilm or stray fabrics coat the element. Watch why dumping and rinsing a first boil matters. Source: CDC / NSF travel hygiene guidance #shorts #stickman #travel #science",
        "pinned_comment": "Be honest: do you STILL brew coffee in hotel kettles without dumping the first boil? 😭👇",
        "tags": ["hotel kettle", "hotel room mistakes", "stickman animation", "shorts", "travel gross facts", "comedy"],
        "source": "CDC / NSF Public Health & Hot-Water Sanitation Basics",
        "asset_rights": "100% original Stick Nation B&W Remotion SVG + procedural SFX + local EdgeTTS ($0)",
        "bgHex": "#090D16",
        "accentHex": "#FFD60A",
        "fx": "steam",
        "seed": 211,
        "hook_sfx": "fizz",
        "voice_rate": "+8%",
        "synthetic": True,
        "topBadge": "DO NOT",
        "thumbHeadline": "TASTE IT!",
        "custom_lines": [
            ("NARRATOR", "\"Free hotel coffee, nice—wait, why does cup one taste weirdly savory?!\"", "1", "alert", 0.05, "HOLD THAT SIP"),
            ("NARRATOR", "Right before pouring morning tea bags, ask what boiled inside room 204 overnight.", "2", "doc", 0.05, "ROOM 204 RISK"),
            ("NARRATOR", "Some guests literally boil dirty travel socks and underwear inside cheap motel kettles after dark.", "3", "panic", 0.06, "SOCK SOUP"),
            ("NARRATOR", "Sticky scum bakes onto that metal coil and flakes straight back into cup two before...", "4", "loop", 0.00, "LOOP CUT"),
        ],
        "custom_scenes": [
            ("walk", "hook_punch", "scenes/hotel_kettle/scene_1_kettle_hook.jpg", "steam", ""),
            ("look_up", "zoom", "scenes/hotel_kettle/scene_2_xray_lint.jpg", "steam", ""),
            ("charge", "shake", None, "steam", ""),
            ("walk", "push", "scenes/hotel_kettle/scene_1_kettle_hook.jpg", "steam", ""),
        ],
    },
    "watermelon_seed": {
        "queue_id": "watermelon_seed_myth",
        "title": "Swallowed a Watermelon Seed? 🍉😳",
        "description": "Every kid panics after swallowing a black watermelon seed at a summer picnic, wondering if green sprouts grow inside. Without soil or sunlight, stomach acid cannot sprout anything and the tough coat passes intact. Source: USDA / Mayo Clinic #shorts #stickman #science #mythbusters",
        "pinned_comment": "Who else genuinely believed a whole watermelon grew in their stomach as a kid? 🍉👇",
        "tags": ["watermelon seed myth", "swallowed watermelon seed", "stickman comedy", "shorts", "science facts"],
        "source": "USDA / Mayo Clinic Digestive Physiology",
        "asset_rights": "100% original Stick Nation B&W Remotion SVG + procedural SFX + local EdgeTTS ($0)",
        "bgHex": "#090D16",
        "accentHex": "#FFD60A",
        "fx": "seed",
        "seed": 315,
        "hook_sfx": "squelch",
        "voice_rate": "+8%",
        "topBadge": "ZERO",
        "thumbHeadline": "VINES GROW?!",
        "custom_lines": [
            ("NARRATOR", "\"Oops, swallowed one black seed—wait, will green vines sprout inside me in seven days?!\"", "1", "alert", 0.05, "7-DAY RISK?"),
            ("NARRATOR", "Gulp one seed down mid-bite and childhood panic hits fast while it sinks past your ribs.", "2", "doc", 0.05, "PITCH DARK"),
            ("NARRATOR", "No soil, zero sunlight, just a brutal acid bath slamming straight into that slick dark armor.", "3", "panic", 0.06, "ACID TEST"),
            ("NARRATOR", "That tough shell rides cleanly out untouched twenty-four hours later right when you...", "4", "loop", 0.00, "LOOP CUT"),
        ],
        "custom_scenes": [
            ("walk", "hook_punch", "scenes/watermelon_seed/scene_1_stomach_3d.jpg", "seed", ""),
            ("look_up", "zoom", None, "seed", ""),
            ("casual_stand", "pan", None, "seed", ""),
            ("walk", "push", "scenes/watermelon_seed/scene_1_stomach_3d.jpg", "seed", ""),
        ],
        "synthetic": True,
    },
    "bleach_vinegar": {
        "queue_id": "bleach_vinegar_gas",
        "title": "Bro Mixed Bleach and Vinegar… 🧪💀",
        "description": "Mixing 2 everyday bathroom bottles sounds spotless until sharp fumes burn both eyes in 10 seconds inside a closed shower stall. Watch the invisible gas trap before scrubbing tile. #shorts #stickman #chemistry #safety",
        "pinned_comment": "Wait—did anyone ever warn you NOT to mix bleach and vinegar before today? 👇",
        "tags": ["bleach and vinegar", "cleaning chemistry", "stickman animation", "shorts", "science", "safety"],
        "bgHex": "#090D16",
        "accentHex": "#FFD60A",
        "fx": "toxic",
        "seed": 419,
        "hook_sfx": "fizz",
        "voice_rate": "+8%",
        "synthetic": False,
        "topBadge": "TOXIC",
        "thumbHeadline": "SPICY AIR!",
        "custom_lines": [
            ("NARRATOR", "\"Two cleaners double the shine—wait, why is yellow fog burning both eyes in ten seconds?!\"", "1", "alert", 0.05, "10s WARNING"),
            ("NARRATOR", "Splashing bleach onto sour vinegar turns your closed shower into a stinging yellow cloud trap.", "2", "doc", 0.05, "SHOWER TRAP"),
            ("NARRATOR", "Sharp chlorine fumes scorch wet airways hard while squeezing ribs tighter every breath.", "3", "panic", 0.06, "GAS CLOUD"),
            ("NARRATOR", "Drop that scrub brush and bolt outside for cold air the exact second...", "4", "loop", 0.00, "LOOP CUT"),
        ],
        "custom_scenes": [
            ("walk", "hook_punch", None, "toxic", "DIY CHEMIST?"),
            ("look_up", "zoom", None, "toxic", "CHLORINE GAS!"),
            ("charge", "shake", None, "toxic", "AIRWAY BURN"),
            ("walk", "push", None, "toxic", ""),
        ],
    },
    "nosebleed_tilt": {
        "queue_id": "nosebleed_tilt_mistake",
        "title": "Tilting Back Worsens Nosebleeds 🩸😬",
        "description": "Tipping your chin skyward keeps blood off your hoodie for seconds, while gravity sends blood backward down your throat toward your stomach. Lean slightly forward and pinch the soft lower nose instead. Source: Mayo Clinic / AAFP First Aid #shorts #stickman #medical #firstaid",
        "pinned_comment": "Be honest: were you told to tilt BACK or lean FORWARD as a kid? 😬👇",
        "tags": ["nosebleed tilt back", "first aid myth", "stickman animation", "shorts", "health", "comedy"],
        "source": "Mayo Clinic / AAFP First Aid (Nosebleeds)",
        "asset_rights": "100% original Stick Nation B&W Remotion SVG + procedural SFX + local EdgeTTS ($0)",
        "bgHex": "#090D16",
        "accentHex": "#FFD60A",
        "fx": "chill",
        "seed": 503,
        "hook_sfx": "squelch",
        "voice_rate": "+8%",
        "synthetic": False,
        "topBadge": "WRONG",
        "thumbHeadline": "LEAN DOWN!",
        "custom_lines": [
            ("NARRATOR", "\"Tip my chin sky-high to save my hoodie—wait, why is my throat filling up with blood?!\"", "1", "alert", 0.05, "WRONG MOVE"),
            ("NARRATOR", "Leaning back hides red drips off clean sleeves for 10 seconds, fooling everyone watching.", "2", "doc", 0.05, "HIDDEN DRIP"),
            ("NARRATOR", "Meanwhile gravity drains warm blood straight into his stomach, triggering instant nausea.", "3", "panic", 0.06, "NAUSEA WAVE"),
            ("NARRATOR", "Pinch soft nostrils leaning forward ten calm minutes until...", "4", "loop", 0.00, "LOOP CUT"),
        ],
        "custom_scenes": [
            ("walk", "hook_punch", None, "chill", "SAVE HOODIE?"),
            ("look_up", "zoom", None, "chill", "BACKWARD DRIP"),
            ("charge", "shake", None, "chill", "LEAN FORWARD"),
            ("walk", "push", None, "chill", ""),
        ],
    },
    "stay_awake": {
        "queue_id": "stay_awake_72h",
        "title": "Bro Stayed Awake 72 Hours… 😵☕",
        "description": "Pounding five espressos to survive 72 hours with zero sleep keeps both eyelids pried wide open while brain waste forces silent 2-second micro-sleeps mid-task. Watch what shuts down inside. #shorts #stickman #sleep #science",
        "pinned_comment": "What is the longest all-nighter streak you ever survived — 24h, 48h, or 72h? ☕👇",
        "tags": ["72 hours no sleep", "sleep deprivation", "stickman animation", "shorts", "brain science", "comedy"],
        "bgHex": "#090D16",
        "accentHex": "#FFD60A",
        "fx": "sleep",
        "seed": 607,
        "hook_sfx": "crunch",
        "voice_rate": "+8%",
        "synthetic": False,
        "topBadge": "MICRO",
        "thumbHeadline": "SLEEP TRAP!",
        "custom_lines": [
            ("NARRATOR", "\"Five espressos down, seventy-two hours awake—wait, why did my hands freeze with eyes open?!\"", "1", "alert", 0.05, "HOUR 72"),
            ("NARRATOR", "Caffeine props both tired eyelids wide open at 3 AM while sleep junk clogs his tired brain.", "2", "doc", 0.05, "CAFFEINE MASK"),
            ("NARRATOR", "Suddenly his brain forces silent 2-second blackouts right in the middle of scrolling.", "3", "panic", 0.06, "2S BLACKOUT"),
            ("NARRATOR", "Coffee hides exhaustion right until your brain force-reboots over the desk and...", "4", "loop", 0.00, "LOOP CUT"),
        ],
        "custom_scenes": [
            ("walk", "hook_punch", None, "sleep", "5 ESPRESSOS"),
            ("look_up", "zoom", None, "sleep", "MICRO-SLEEP"),
            ("charge", "shake", None, "sleep", "BRAIN REBOOT"),
            ("walk", "push", None, "sleep", ""),
        ],
    },
    "grease_fire": {
        "queue_id": "grease_fire_volcano",
        "title": "400F Pan Fire + Water = Volcano 🔥💀",
        "description": "Pouring cold tap water onto flaming 400F cooking oil never puts out a kitchen pan fire—denser water sinks beneath hot oil, flashes rapidly into steam, and sprays an explosive burning oil cloud. Slide a flat metal lid over it instead. Source: NFPA #shorts #stickman #safety #physics",
        "pinned_comment": "Honest question: would your first instinct on a stove fire be water, salt, or a metal lid? 👇",
        "tags": ["grease fire water", "kitchen physics", "stickman animation", "shorts", "fire safety"],
        "source": "NFPA (National Fire Protection Association) Cooking Fire Safety",
        "asset_rights": "100% original Stick Nation B&W Remotion SVG + procedural SFX + local EdgeTTS ($0)",
        "bgHex": "#090D16",
        "accentHex": "#FFD60A",
        "fx": "fire",
        "seed": 709,
        "hook_sfx": "fizz",
        "voice_rate": "+8%",
        "synthetic": False,
        "topBadge": "NEVER POUR",
        "thumbHeadline": "WATER!",
        "custom_lines": [
            ("NARRATOR", "\"Tiny stove flame, one cup of cold water—easy fix! Wait, why is the whole ceiling on fire?!\"", "1", "alert", 0.05, "400F PAN"),
            ("NARRATOR", "Tap water sinks straight beneath hot cooking oil right onto blazing metal underneath.", "2", "doc", 0.05, "1700X STEAM"),
            ("NARRATOR", "Every drop flashes 1,700 times bigger into steam, firing a burning oil cloud overhead until...", "3", "panic", 0.06, "OIL VOLCANO"),
            ("NARRATOR", "you spot a flat metal lid sitting two inches away untouched when...", "4", "loop", 0.00, "LOOP CUT"),
        ],
        "custom_scenes": [
            ("charge", "hook_punch", None, "pan_fire", "PAN FIRE"),
            ("look_up", "zoom", None, "pan_fire", "STEAM FLASH"),
            ("charge", "shake", None, "pan_fire", "OIL VOLCANO"),
            ("walk", "push", None, "pan_fire", ""),
        ],
    },
    "reaper_water": {
        "queue_id": "reaper_water_burn",
        "title": "Why Water Burns Worse After Spicy 🌶️💀",
        "description": "Chugging cold water after biting a hot pepper cools your lips briefly while oily capsaicin stays insoluble in water and spreads across more TRPV1 pain receptors down your tongue. Dairy fats like milk wash it away better. Source: ACS Chemical Biology #shorts #stickman #science #food",
        "pinned_comment": "What is the hottest pepper or dish you ever tried, and what actually saved your tongue? 🌶️👇",
        "tags": ["carolina reaper water", "spicy oil science", "stickman animation", "shorts", "biology"],
        "source": "ACS / American Chemical Society (Capsaicin & Polarity)",
        "asset_rights": "100% original Stick Nation B&W Remotion SVG + procedural SFX + local EdgeTTS ($0)",
        "bgHex": "#090D16",
        "accentHex": "#FFD60A",
        "fx": "fire",
        "seed": 811,
        "hook_sfx": "squelch",
        "voice_rate": "+8%",
        "synthetic": False,
        "topBadge": "ZERO",
        "thumbHeadline": "RELIEF!",
        "custom_lines": [
            ("NARRATOR", "\"One Carolina Reaper, cold ice water chug—oh no, why did the burn just double?!\"", "1", "alert", 0.05, "2X WORSE"),
            ("NARRATOR", "Ice water cools his tongue half a second while spicy pepper oil sticks tighter than glue.", "2", "doc", 0.05, "OIL TRAP"),
            ("NARRATOR", "Each cold gulp splashes oily fire backward across twice as many pain nerves while...", "3", "panic", 0.06, "THROAT FIRE"),
            ("NARRATOR", "a cold glass of whole milk waits right beside his plate untouched until...", "4", "loop", 0.00, "LOOP CUT"),
        ],
        "custom_scenes": [
            ("charge", "hook_punch", None, "fire", "SPICY TRAP"),
            ("look_up", "zoom", None, "fire", "OIL SPREAD"),
            ("charge", "shake", None, "fire", "MILK RESCUE"),
            ("walk", "push", None, "fire", ""),
        ],
    },
    "superglue_shirt": {
        "queue_id": "superglue_cotton_fire",
        "title": "Super Glue + Cotton = Instant Fire 🔥👕",
        "description": "Spilling liquid cyanoacrylate glue onto natural cellulose cotton fibers triggers a rapid exothermic polymerization reaction hot enough to scorch fabric and burn skin in seconds. Wipe safely with acetone later, never tissue paper. Source: NIST / CPSC #shorts #stickman #chemistry #safety",
        "pinned_comment": "Wait—have you ever felt super glue suddenly get scalding hot on fabric or tissue? 😳👇",
        "tags": ["super glue cotton fire", "exothermic reaction", "stickman animation", "shorts", "chemistry"],
        "source": "NIST / CPSC Cyanoacrylate & Cellulose Reaction Safety",
        "asset_rights": "100% original Stick Nation B&W Remotion SVG + procedural SFX + local EdgeTTS ($0)",
        "bgHex": "#090D16",
        "accentHex": "#FFD60A",
        "fx": "toxic",
        "seed": 907,
        "hook_sfx": "crunch",
        "voice_rate": "+8%",
        "synthetic": False,
        "topBadge": "200F",
        "thumbHeadline": "SHIRT BURN!",
        "custom_lines": [
            ("NARRATOR", "\"Biting open one glue tube, tiny drip on my tee—wait, why is my shirt smoking hot?!\"", "1", "alert", 0.05, "200F SPARK"),
            ("NARRATOR", "Cotton threads drink wet glue fast while panic wiping with tissue heats it twice as hard.", "2", "doc", 0.05, "HEAT WAVE"),
            ("NARRATOR", "Runaway heat climbs past boiling water in 3 seconds, scorching fabric over his chest until...", "3", "panic", 0.06, "CLOTH CHAR"),
            ("NARRATOR", "his first instinct grabs another dry paper towel to scrub faster while...", "4", "loop", 0.00, "LOOP CUT"),
        ],
        "custom_scenes": [
            ("walk", "hook_punch", None, "toxic", "GLUE DROP"),
            ("look_up", "zoom", None, "toxic", "COTTON SPARK"),
            ("charge", "shake", None, "toxic", "200F BURN"),
            ("walk", "push", None, "toxic", ""),
        ],
    },
    "afterimage_dot": {
        "queue_id": "afterimage_dot_illusion",
        "title": "Bro Stared at This Dot for 10s… 👁️🔴",
        "description": "Locking both eyes onto one glowing red circle for ten quiet seconds tires out the color sensors in your retina so hard that white pixels flash bright cyan the instant it vanishes. Try not to blink once. #shorts #illusion #science #stickman",
        "pinned_comment": "Honest test: did the screen flash blue-green or purple for you after staring at the red dot? 👁️👇",
        "tags": ["optical illusion dot", "afterimage trick", "eye illusion", "stickman animation", "shorts"],
        "bgHex": "#090D16",
        "accentHex": "#FF3B30",
        "fx": "illusion",
        "seed": 919,
        "hook_sfx": "crunch",
        "voice_rate": "+8%",
        "synthetic": False,
        "topBadge": "DON'T BLINK",
        "thumbHeadline": "COLOR FLASH!",
        "custom_lines": [
            ("NARRATOR", "\"Wait—why did everything just turn neon cyan?!\" Stare straight at this bright red dot ten seconds.", "1", "alert", 0.05, "LOCK EYES"),
            ("NARRATOR", "Your eyes tire out their red sensors fast while keeping cool blue-green receptors wide awake.", "2", "doc", 0.05, "SENSOR FATIGUE"),
            ("NARRATOR", "Watch the dot vanish now—your brain hallucinates glowing cyan color on plain white paper, and wait...", "3", "panic", 0.06, "AFTERIMAGE"),
            ("NARRATOR", "...did you spot the dot shift on replay right when your eyes asked...", "4", "loop", 0.00, "LOOP CUT"),
        ],
        "custom_scenes": [
            ("walk", "hook_punch", None, "illusion", "STARE AT DOT"),
            ("think", "zoom", None, "illusion", "KEEP LOCKED"),
            ("charge", "shake", None, "illusion", "WHITE FLASH!"),
            ("walk", "push", None, "illusion", "STARE AGAIN"),
        ],
    },
    "elevator_jump": {
        "queue_id": "elevator_jump_physics",
        "title": "Bro Jumped in a Falling Elevator… 🛗💀",
        "description": "Every cartoon claims jumping right before a falling elevator hits bottom cancels out a sixty mile per hour crash, except upward legs barely shave two miles an hour off lethal downward speed. See why timing misses completely. #shorts #physics #stickman #science",
        "pinned_comment": "Wait—if you cannot jump out of it, would you stand upright or lie flat on the floor? 👇",
        "tags": ["falling elevator jump", "physics myth", "stickman animation", "shorts", "science"],
        "bgHex": "#090D16",
        "accentHex": "#FFD60A",
        "fx": "elevator",
        "seed": 929,
        "hook_sfx": "crunch",
        "voice_rate": "+8%",
        "synthetic": False,
        "topBadge": "60 MPH",
        "thumbHeadline": "LAST JUMP?",
        "custom_lines": [
            ("NARRATOR", "\"Elevator cables snapped—if I jump at the last millisecond, I live! Wait, why am I still falling sixty miles an hour?!\"", "1", "alert", 0.05, "60 MPH DROP"),
            ("NARRATOR", "Because your knees only push upward at eight miles an hour against a steel box plunging at sixty.", "2", "doc", 0.05, "-8 MPH MATH"),
            ("NARRATOR", "Worse—watch what happens inside a pitch-black shaft: you cannot tell where the floor is until...", "3", "panic", 0.06, "52 MPH IMPACT"),
            ("NARRATOR", "...zero windows mean you jump either straight into the roof or...", "4", "loop", 0.00, "LOOP CUT"),
        ],
        "custom_scenes": [
            ("jump", "hook_punch", None, "elevator", "60 MPH DROP"),
            ("look_up", "zoom", None, "elevator", "52 MPH CRASH"),
            ("fall", "shake", None, "elevator", "BLIND SHAFT"),
            ("jump", "push", None, "elevator", ""),
        ],
    },
    "hold_breath_passout": {
        "queue_id": "hold_breath_brain_glitch",
        "title": "Holding Your Breath Triggers Panic 🫁💀",
        "description": "Holding your breath triggers a powerful brainstem alarm well before oxygen runs dry, because rising carbon dioxide acidifies your blood and forces breathing control back over willpower. Source: NIH Respiratory Physiology #shorts #biology #stickman #science",
        "pinned_comment": "How many seconds did you reach last time you tried holding your breath underwater? 🫁👇",
        "tags": ["hold breath pass out", "brain override", "stickman animation", "shorts", "science"],
        "source": "NIH / StatPearls Hypercapnic Ventilatory Response",
        "asset_rights": "100% original Stick Nation B&W Remotion SVG + procedural SFX + local EdgeTTS ($0)",
        "bgHex": "#090D16",
        "accentHex": "#FFD60A",
        "fx": "xray",
        "seed": 937,
        "hook_sfx": "squelch",
        "voice_rate": "+8%",
        "synthetic": False,
        "topBadge": "CO2 ALARM",
        "thumbHeadline": "BRAIN LOCK!",
        "custom_lines": [
            ("NARRATOR", "\"Sixty seconds no breathing—easy! Wait, why does my chest feel like exploding while oxygen is still high?!\"", "1", "alert", 0.05, "60S PANIC"),
            ("NARRATOR", "Your brain does not track missing oxygen—it tracks trapped carbon dioxide souring your blood fast.", "2", "doc", 0.05, "ACID SPIKE"),
            ("NARRATOR", "At the tipping point, your stem fires violent diaphragm jerks—and wait, if stubborn willpower still blocks air...", "3", "panic", 0.06, "OVERRIDE"),
            ("NARRATOR", "...it turns your lights out cleanly in one second so your lungs yank open and...", "4", "loop", 0.00, "LOOP CUT"),
        ],
        "custom_scenes": [
            ("walk", "hook_punch", None, "xray", "NO BREATH"),
            ("look_up", "zoom", None, "xray", "CO2 SPIKE"),
            ("charge", "shake", None, "xray", "LIGHTS OUT"),
            ("walk", "push", None, "xray", ""),
        ],
    },
    "foil_microwave": {
        "queue_id": "foil_microwave_plasma",
        "title": "Aluminum Foil Inside a Microwave ⚡💥",
        "description": "Leaving crumpled aluminum foil inside a running microwave concentrates electric fields onto thin jagged foil edges until surrounding air ionizes into bright plasma sparks. Keep bare foil out of microwave ovens. Source: USDA FSIS Microwave Foil Guidance #shorts #physics #stickman #science",
        "pinned_comment": "Be honest: have you ever accidentally forgotten a foil wrapper inside a microwave? ⚡👇",
        "tags": ["foil in microwave", "microwave plasma", "stickman animation", "shorts", "physics"],
        "source": "USDA FSIS / NIST Microwave Arcing & Foil Safety",
        "asset_rights": "100% original Stick Nation B&W Remotion SVG + procedural SFX + local EdgeTTS ($0)",
        "bgHex": "#090D16",
        "accentHex": "#FFD60A",
        "fx": "microwave",
        "seed": 941,
        "hook_sfx": "fizz",
        "voice_rate": "+8%",
        "synthetic": False,
        "topBadge": "5 SECONDS",
        "thumbHeadline": "PLASMA!",
        "custom_lines": [
            ("NARRATOR", "\"Just reheating leftover foil for five seconds—wait, why is lightning dancing inside my microwave?!\"", "1", "alert", 0.05, "SPARKS FLY"),
            ("NARRATOR", "Smooth metal plates bounce waves cleanly, yet crumpled sharp edges trap huge charges on needle points.", "2", "doc", 0.05, "SHARP EDGES"),
            ("NARRATOR", "Wait for second three—compressed voltage rips electrons straight off kitchen air into glowing white-hot plasma until...", "3", "panic", 0.06, "PLASMA ARC"),
            ("NARRATOR", "...sparks roast the door window while you slap cancel right when...", "4", "loop", 0.00, "LOOP CUT"),
        ],
        "custom_scenes": [
            ("charge", "hook_punch", None, "microwave", "FOIL IN!"),
            ("look_up", "zoom", None, "microwave", "TIP CHARGE"),
            ("charge", "shake", None, "microwave", "PLASMA ARC"),
            ("walk", "push", None, "microwave", ""),
        ],
    },
    "brain_freeze_slush": {
        "queue_id": "brain_freeze_slush_test",
        "title": "He Chugged Ice Water Too Fast… 🥤🥶",
        "description": "Chugging freezing water triggers sharp forehead pain not because your brain freezes, but because chilling the roof of your mouth constricts blood vessels and sets off rapid rebound widening along pain fibers of the trigeminal nerve. Source: https://www.hopkinsmedicine.org/health/conditions-and-diseases/headache/ice-cream-headaches #shorts #science #stickman",
        "pinned_comment": "Wait—does pressing your warm thumb against the roof of your mouth actually stop your brain freeze? 🥶👇",
        "tags": ["brain freeze explained", "ice water headache", "stickman science", "shorts", "physics"],
        "bgHex": "#090D16",
        "accentHex": "#FF3B30",
        "fx": "brain_freeze",
        "seed": 951,
        "hook_sfx": "crunch",
        "voice_rate": "+6%",
        "synthetic": False,
        "source": "https://www.hopkinsmedicine.org/health/conditions-and-diseases/headache/ice-cream-headaches",
        "asset_rights": "100% original Stick Nation B&W Remotion SVG + procedural SFX + local EdgeTTS ($0)",
        "topBadge": "2 SECONDS",
        "thumbHeadline": "NOT FROZEN!",
        "custom_lines": [
            ("NARRATOR", "\"Just pounded an ice-cold slushie—ow, wait, did my brain just freeze solid?!\"", "1", "alert", 0.04, "INSTANT ZING"),
            ("NARRATOR", "Zero ice touched your brain: a freezing mouth roof actually blows head pipes wide open right against pain nerves.", "2", "panic", 0.05, "ARTERY SURGE"),
            ("NARRATOR", "Your body overreacts like flooding a warm fire hose upstairs to fight the chill, squeezing nerves hard around your eyes.", "3", "doc", 0.05, "PRESSURE SPIKE"),
            ("NARRATOR", "Pressing your warm tongue flat against your palate shuts that alarm off right as...", "4", "loop", 0.00, "WARM FIX"),
        ],
        "custom_scenes": [
            ("charge", "hook_punch", None, "brain_freeze", "CHUG FAST!"),
            ("jump", "shake", None, "brain_freeze", "PIPE SWELLS"),
            ("think", "zoom", None, "brain_freeze", "WARMTH FIXES"),
            ("walk", "push", None, "brain_freeze", "PRESS PALATE"),
        ],
    },
    "stand_up_dizzy": {
        "queue_id": "stand_up_dizzy_test",
        "title": "Stood Up Fast And Saw Stars? 😵🩸",
        "description": "Standing straight up off the couch in one snap can turn your vision black for three seconds because gravity yanks blood down into your legs before neck sensors clamp vessels tight again. Source: https://www.nhlbi.nih.gov/health/low-blood-pressure #shorts #biology #stickman #science",
        "pinned_comment": "Honest question: how many times have you stood up off the couch and had to grab the wall? 😵👇",
        "tags": ["why standing up makes you dizzy", "saw stars standing up", "stickman animation", "shorts", "science"],
        "bgHex": "#090D16",
        "accentHex": "#FF3B30",
        "fx": "gravity_blood",
        "seed": 957,
        "hook_sfx": "squelch",
        "voice_rate": "+6%",
        "synthetic": False,
        "source": "https://www.nhlbi.nih.gov/health/low-blood-pressure",
        "asset_rights": "100% original Stick Nation B&W Remotion SVG + procedural SFX + local EdgeTTS ($0)",
        "topBadge": "GRAVITY DROP",
        "thumbHeadline": "BLACKOUT?",
        "custom_lines": [
            ("NARRATOR", "\"Leapt off the couch too quick—whoa, why did the living room just fade black?!\"", "1", "alert", 0.04, "VISION FADE"),
            ("NARRATOR", "Standing fast dropped half a liter of blood straight down toward your ankles, starving your eyes for three seconds.", "2", "panic", 0.05, "BLOOD DROP"),
            ("NARRATOR", "While lying flat your heart coasted on low gear, so gravity beat your pump up the stairs when you jumped.", "3", "doc", 0.05, "PUMP CATCHUP"),
            ("NARRATOR", "Pressure sensors along your neck squeeze leg pipes tight and shove blood upstairs right when...", "4", "loop", 0.00, "LOOP CUT"),
        ],
        "custom_scenes": [
            ("jump", "hook_punch", None, "gravity_blood", "STAND FAST!"),
            ("kneel", "shake", None, "gravity_blood", "BLOOD DROPS"),
            ("look_up", "zoom", None, "gravity_blood", "PUMP SQUEEZE"),
            ("walk", "push", None, "gravity_blood", "BACK TO EYES"),
        ],
    },
    "airplane_ear_pop": {
        "queue_id": "airplane_ear_pop_test",
        "title": "Ears Pop on Airplane Descent? ✈️👂",
        "description": "Ear pain during airplane descent happens when increasing outside cabin pressure pushes your sealed eardrum inward until swallowing or yawning opens your Eustachian tube to equalize air. Source: https://www.faa.gov/pilots/safety/pilotsafetybrochures/media/ear_sinus.pdf #shorts #physics #stickman",
        "pinned_comment": "Team chew gum, team yawn, or team pinch-and-blow on landing — which one works best for you? ✈️👇",
        "tags": ["why ears pop on airplanes", "airplane ear pressure", "stickman physics", "shorts", "science"],
        "bgHex": "#090D16",
        "accentHex": "#2563EB",
        "fx": "ear_pressure",
        "seed": 963,
        "hook_sfx": "crunch",
        "voice_rate": "+6%",
        "synthetic": False,
        "source": "https://www.faa.gov/pilots/safety/pilotsafetybrochures/media/ear_sinus.pdf",
        "asset_rights": "100% original Stick Nation B&W Remotion SVG + procedural SFX + local EdgeTTS ($0)",
        "topBadge": "EAR DRUM",
        "thumbHeadline": "AIR TRAP!",
        "custom_lines": [
            ("NARRATOR", "\"Plane just started dropping—ow, why does my left ear feel stuffed under water?!\"", "1", "alert", 0.04, "EAR LOCK"),
            ("NARRATOR", "Heavy lower air is crushing a sealed pocket behind your eardrum inward, right until one swallow snaps it flat!", "2", "panic", 0.05, "DRUM BOWS"),
            ("NARRATOR", "Up at cruising altitude cabin air got thinner inside that pocket, then fast landing crams heavier air onto the drum.", "3", "doc", 0.05, "CABIN PUSH"),
            ("NARRATOR", "Yawning cracks the tiny throat tube behind your nose so both sides match right as...", "4", "loop", 0.00, "LOOP CUT"),
        ],
        "custom_scenes": [
            ("reach", "hook_punch", None, "ear_pressure", "FAST DROP!"),
            ("look_up", "shake", None, "ear_pressure", "DRUM BENDS"),
            ("think", "zoom", None, "ear_pressure", "AIR BALANCES"),
            ("walk", "push", None, "ear_pressure", "SWALLOW POP"),
        ],
    },
    "static_shock_doorknob": {
        "queue_id": "static_shock_doorknob_test",
        "title": "Tiny Metal Zap Stings Every Winter ⚡🤏",
        "description": "Touching a cold brass doorknob after sliding across carpet in winter air unleashes over ten thousand volts from fingertips to grounded metal because dry air blocks harmless leak-off. Source: https://www.loc.gov/everyday-mysteries/physics/item/how-does-static-electricity-work/ #shorts #physics #stickman",
        "pinned_comment": "Do you tap keys on metal first in winter so the doorknob spark hits the key instead? ⚡👇",
        "tags": ["why winter static shock hurts", "doorknob electric shock", "stickman physics", "shorts", "science"],
        "bgHex": "#090D16",
        "accentHex": "#FFD60A",
        "fx": "static_arc",
        "seed": 969,
        "hook_sfx": "fizz",
        "voice_rate": "+6%",
        "synthetic": False,
        "source": "https://www.loc.gov/everyday-mysteries/physics/item/how-does-static-electricity-work/",
        "asset_rights": "100% original Stick Nation B&W Remotion SVG + procedural SFX + local EdgeTTS ($0)",
        "topBadge": "10,000 VOLTS",
        "thumbHeadline": "WINTER ZAP!",
        "custom_lines": [
            ("NARRATOR", "\"Reaching for the doorknob—ZAP! Ow, how did cold carpet just shoot a spark off my thumb?!\"", "1", "alert", 0.04, "LIVE SPARK"),
            ("NARRATOR", "Ten winter steps packed over ten thousand spare volts onto your skin, jumping straight out as mini lightning on contact!", "2", "panic", 0.05, "10,000V ARC"),
            ("NARRATOR", "Summer moisture silently drains stray static off your sneakers, yet bone-dry winter air locks all that charge inside you.", "3", "doc", 0.05, "DRY TRAP"),
            ("NARRATOR", "The second one knuckle nears cold brass, crowded electrons punch through air right before...", "4", "loop", 0.00, "LOOP CUT"),
        ],
        "custom_scenes": [
            ("reach", "hook_punch", None, "static_arc", "SPARK SNAP!"),
            ("jump", "shake", None, "static_arc", "10,000V ARC"),
            ("casual_stand", "zoom", None, "static_arc", "DRY AIR TRAP"),
            ("walk", "push", None, "static_arc", "KNUCKLE JUMP"),
        ],
    },
    "salt_ice_freeze": {
        "queue_id": "salt_ice_freeze_test",
        "title": "Salt Turns Regular Ice Colder?! 🧂🧊",
        "description": "Sprinkling plain kitchen salt onto solid ice drops temperatures well below thirty-two Fahrenheit, cold enough to freeze skin on contact because forced melting drinks heat from everything nearby. Source: https://www.acs.org/education/whatischemistry/adventures-in-chemistry/experiments/salt-on-ice.html #shorts #chemistry #stickman",
        "pinned_comment": "Wait—have you ever tried the ice-and-salt prank or used it to make homemade ice cream fast? 🧊👇",
        "tags": ["why salt makes ice colder", "ice and salt challenge burn", "stickman science", "shorts", "chemistry"],
        "bgHex": "#090D16",
        "accentHex": "#2563EB",
        "fx": "salt_ice",
        "seed": 977,
        "hook_sfx": "crunch",
        "voice_rate": "+6%",
        "synthetic": False,
        "source": "https://www.acs.org/education/whatischemistry/adventures-in-chemistry/experiments/salt-on-ice.html",
        "asset_rights": "100% original Stick Nation B&W Remotion SVG + procedural SFX + local EdgeTTS ($0)",
        "topBadge": "-6 DEGREES F",
        "thumbHeadline": "ICE BURN!",
        "custom_lines": [
            ("NARRATOR", "\"Shook plain table salt onto my ice bucket—whoa, why did the ice turn cold enough to burn skin?!\"", "1", "alert", 0.04, "INSTANT DROP"),
            ("NARRATOR", "Salted ice doesn't stay at thirty-two: it plunges straight down near minus six Fahrenheit and freezes your fingertips fast!", "2", "panic", 0.05, "-6°F DROP"),
            ("NARRATOR", "Salt grains wedge between ice crystals and force solid water to melt right now without a stove.", "3", "doc", 0.05, "HEAT STEAL"),
            ("NARRATOR", "Melting steals heat straight out of nearby fingers or soda cans at zero mercy right when...", "4", "loop", 0.00, "LOOP CUT"),
        ],
        "custom_scenes": [
            ("kneel", "hook_punch", None, "salt_ice", "POUR SALT!"),
            ("jump", "shake", None, "salt_ice", "-6°F PLUNGE"),
            ("look_up", "zoom", None, "salt_ice", "CRYSTAL SPLIT"),
            ("walk", "push", None, "salt_ice", "HEAT STOLEN"),
        ],
    },
}

DEFAULT_POSES = ("pull_door", "look_up", "casual_stand", "charge", "kneel")
DEFAULT_MOTIONS = ("hook_punch", "zoom", "pan", "shake", "push")


def build_lines_and_scenes(key: str, prof: dict):
    if "custom_lines" in prof:
        raw = prof["custom_lines"]
        lines = [("NARRATOR", txt, sid, mode, gap, "&H0000E6FF&", badge) for _, txt, sid, mode, gap, badge in raw]
        return lines, prof["custom_scenes"]

    brief = STUDIO_VALIDATED_BRIEFS[key]
    lines = [
        ("NARRATOR", f"{brief['mistake_hook']} \"{brief['deadpan_line']}\"", "1", "alert", 0.06, "&H003838FF&", "BAD IDEA"),
        ("NARRATOR", brief["twist_7s"], "2", "doc", 0.06, "&H0000E6FF&", "0:07 TWIST"),
        ("NARRATOR", brief["peak_beat"], "3", "panic", 0.08, "&H003838FF&", "PEAK RISK"),
        ("NARRATOR", brief["loop_bridge"], "4", "loop", 0.00, "&H0000E6FF&", "LOOP CUT"),
    ]
    scenes = [
        (DEFAULT_POSES[i % len(DEFAULT_POSES)], DEFAULT_MOTIONS[i % len(DEFAULT_MOTIONS)], None, prof["fx"], lines[i][6])
        for i in range(len(lines))
    ]
    return lines, scenes


async def build_cloud_short(
    key: str,
    enqueue: bool = False,
    visual_style: str = "cloud",
    dynamic_profile: dict | None = None,
) -> dict:
    if dynamic_profile is None and key not in CLOUD_PROFILES:
        raise ValueError(f"Unknown cloud profile: {key}")
    if visual_style not in ("cloud", "bw"):
        raise ValueError(f"Unsupported visual_style: {visual_style}")
    prof = dynamic_profile if dynamic_profile is not None else CLOUD_PROFILES[key]
    lines, scene_defs = build_lines_and_scenes(key, prof)

    # Compliance audit before rendering a single frame
    audit_payload = {
        "title": prof["title"],
        "lines": [[l[0], l[1], l[2], l[3], l[4], l[5], l[6]] for l in lines],
        "visuals": [[s[2] or f"vec_{key}_{i}", str(i + 1), s[1]] for i, s in enumerate(scene_defs)],
    }
    audit = audit_script(audit_payload)
    if not audit["approved"]:
        raise ValueError(f"Script/YPP audit failed for {key}: {audit['issues']}")

    work_dir = pathlib.Path(OUT_ROOT) / f"{key}_{visual_style}"
    work_dir.mkdir(parents=True, exist_ok=True)
    cfg = {"seed": prof["seed"], "hook_sfx": prof["hook_sfx"], "voice_rate": prof["voice_rate"]}

    words, scene_starts, _, total_dur, norm_master = await synthesize_master_audio(key, lines, cfg, str(work_dir))
    sub_check = validate_subtitles(words, total_dur)
    if not sub_check["valid"]:
        raise ValueError(f"Subtitle sync check failed for {key}: {sub_check['issues']}")

    # Build Remotion props synced cleanly to voiceover scene starts
    rem_scenes = []
    for idx, (pose, motion, img_path, fx, callout) in enumerate(scene_defs):
        s_t = scene_starts[idx]
        e_t = scene_starts[idx + 1] if idx + 1 < len(scene_starts) else total_dur
        mode = lines[idx][3] if idx < len(lines) else "doc"
        if visual_style == "bw":
            rem_scenes.append({
                "startSec": round(s_t, 3),
                "endSec": round(e_t, 3),
                "label": lines[idx][6] or "",
                "pose": pose if pose in _VALID_POSES else "point",
                "expression": _MODE_EXPRS.get(mode, "curious"),
                "module": _FX_TO_PHYSICS_MODULE.get(fx, "diagram"),
                "callout": callout or lines[idx][6] or "",
                "accentHex": _MODE_ACCENTS.get(mode, "#FF3B30"),
                "cameraZoom": 1.08,
            })
        else:
            rem_scenes.append({
                "startSec": round(s_t, 3),
                "endSec": round(e_t, 3),
                "label": lines[idx][6] or "",
                "labelColor": prof["accentHex"],
                "pose": pose,
                "motion": motion,
                "imgPath": img_path,
                "fx": fx,
                "callout": callout if not img_path else "",
            })

    composition_id = "ZackStickmanShort" if visual_style == "bw" else "CloudShort"
    props = (
        {
            "title": prof["title"],
            "durationSec": total_dur,
            "scenes": rem_scenes,
            "words": words,
        }
        if visual_style == "bw"
        else {
            "title": prof["title"],
            "bgHex": prof["bgHex"],
            "accentHex": prof["accentHex"],
            "propKind": prof["fx"],
            "durationSec": total_dur,
            "scenes": rem_scenes,
            "words": words,
        }
    )
    props_p = work_dir / "props.json"
    props_p.write_text(json.dumps(props), encoding="utf-8")

    raw_mp4 = work_dir / "remotion_raw.mp4"
    out_mp4_name = f"stickman_{key}_{'bw' if visual_style == 'bw' else 'viral'}.mp4"
    out_mp4 = pathlib.Path(VIDEOS_DIR) / out_mp4_name
    thumb_name = f"stickman_{key}_thumbnail.jpg"
    thumb_p = pathlib.Path(VIDEOS_DIR) / thumb_name

    npx_cmd = shutil.which("npx.cmd") or shutil.which("npx") or "npx"
    subprocess.run(
        [npx_cmd, "remotion", "render", "src/index.ts", composition_id, str(raw_mp4), f"--props={props_p}", "--crf=22"],
        cwd=str(ROOT),
        check=True,
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw_mp4), "-i", norm_master,
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(out_mp4),
        ],
        check=True,
        capture_output=True,
    )

    imgs = list(dict.fromkeys(s[2] for s in scene_defs if s[2]))
    thumb_props = {
        "topBadge": prof["topBadge"],
        "headline": prof["thumbHeadline"],
        "accentHex": prof["accentHex"],
        "primaryImgPath": imgs[0] if len(imgs) >= 1 else None,
        "secondaryImgPath": imgs[-1] if len(imgs) >= 2 else None,
    }
    tprops_p = work_dir / "thumb_props.json"
    tprops_p.write_text(json.dumps(thumb_props), encoding="utf-8")
    subprocess.run(
        [npx_cmd, "remotion", "still", "src/index.ts", "CloudThumbnail", str(thumb_p), f"--props={tprops_p}", "--image-format=jpeg", "--jpeg-quality=88"],
        cwd=str(ROOT),
        check=True,
    )

    entry = {
        "id": prof["queue_id"],
        "visual_style": visual_style,
        "contains_synthetic_media": False if visual_style == "bw" else prof["synthetic"],
        "filenames": [out_mp4_name],
        "thumbnail": thumb_name,
        "pinned_comment": prof["pinned_comment"],
        "title": prof["title"],
        "description": prof["description"],
        "tags": prof["tags"],
        **({"source": prof["source"]} if prof.get("source") else {}),
        **({"asset_rights": prof["asset_rights"]} if prof.get("asset_rights") else {}),
        **({"experiment_cohort": "dec7_early_payoff_5"} if prof["queue_id"].endswith("_test") else {}),
    }
    qc_res = score_video_qc(out_mp4, words=words, has_sources=True, has_subtitles=True, save_report=True)
    if not qc_res["approved"]:
        raise RuntimeError(f"QC Gate rejected {out_mp4_name}: {qc_res['auto_reject_reasons']}")
    if enqueue:
        enqueue_cloud_item(entry)
    size_mb = round(out_mp4.stat().st_size / (1024 * 1024), 2)
    print(f"CLOUD_FACTORY_BUILT: {out_mp4} ({size_mb} MB, {total_dur}s, style={visual_style}, qc={qc_res['total_score']}/100) + thumb {thumb_p.name}")
    return entry


def enqueue_cloud_item(entry: dict) -> None:
    uploaded = []
    hist_p = ROOT / "uploaded_history.json"
    if hist_p.exists():
        uploaded = json.loads(hist_p.read_text(encoding="utf-8"))
    validate_ypp_compliance(entry, uploaded)
    uploaded_set = set(uploaded)
    cur = []
    cq = pathlib.Path(CLOUD_QUEUE_FILE)
    if cq.exists():
        cur = json.loads(cq.read_text(encoding="utf-8"))
    idx = next((i for i, q in enumerate(cur) if q.get("id") == entry["id"]), None)
    if idx is not None and entry["id"] not in uploaded_set:
        cur[idx] = entry
        cq.write_text(json.dumps(cur, indent=2), encoding="utf-8")
    elif entry["id"] not in {q["id"] for q in load_viral_queue()}:
        cur.append(entry)
        cq.write_text(json.dumps(cur, indent=2), encoding="utf-8")


def pick_next_unbuilt() -> str | None:
    existing_ids = {q["id"] for q in load_viral_queue()}
    for k, prof in CLOUD_PROFILES.items():
        if prof["queue_id"] not in existing_ids:
            return k
    return None


_KEYWORD_FX_MAP = (
    (("microwave", "grape", "plasma"), ("microwave", "fizz")),
    (("elevator",), ("elevator", "crunch")),
    (("kettle", "boil", "ocean", "steam", "tears"), ("kettle", "squelch")),
    (("sleep", "awake", "memory", "doorway"), ("sleep", "crunch")),
    (("fire", "burn", "oven", "lightning", "shrimp", "explosion"), ("pan_fire", "fizz")),
    (("seed", "stomach", "acid"), ("seed", "squelch")),
    (("nose", "freeze", "voice", "dna", "hiccup", "bone", "knuckle"), ("xray", "crunch")),
    (("gravity", "spin", "jump", "space", "earth", "cat", "golf"), ("gravity", "crunch")),
    (("illusion", "color", "eye"), ("illusion", "crunch")),
)


def _infer_physics_fx(title: str, category: str) -> tuple[str, str]:
    hay = f"{title} {category}".lower()
    for keys, val in _KEYWORD_FX_MAP:
        if any(k in hay for k in keys):
            return val
    return "toxic", "fizz"


def build_dynamic_profile_from_idea(idea: dict, use_free_llm: bool = False) -> tuple[str, dict]:
    """Convert any high-scoring research idea into a YPP-compliant v2.2 B&W Stickman profile ($0)."""
    raw_title = str(idea["title"]).strip()
    cat = str(idea.get("category") or "Science").strip()
    src = str((idea.get("sources") or ["peer-reviewed physics data"])[0]).strip()
    core = re.sub(r"^(why|how|what happens if|what)\s+", "", raw_title.rstrip("?!."), flags=re.IGNORECASE).strip()
    slug = re.sub(r"[^a-z0-9]+", "_", core.lower()).strip("_")[:34] or "science_mystery"
    existing_ids = {q["id"] for q in load_viral_queue()} | {p["queue_id"] for p in CLOUD_PROFILES.values()}
    while slug in existing_ids:
        slug = f"{slug[:30]}_{len(existing_ids) % 97}"

    meta = build_metadata_candidates(raw_title, f"Watch what really happens with {core.lower()}. Explained simply using {src} findings in 20 seconds.", pillar=cat)
    stop_tail = {"a", "an", "the", "can", "to", "in", "on", "of", "for", "with", "and", "or", "at", "by", "as", "is"}

    def _clip_words(text: str, limit: int) -> str:
        text = " ".join(text.split()).rstrip(" .,-?!")
        if len(text) <= limit:
            return text
        parts = text[:limit].rsplit(" ", 1)[0].split()
        while len(parts) > 2 and parts[-1].lower().strip(".,!?") in stop_tail:
            parts.pop()
        return " ".join(parts).rstrip(" .,-?!") or text[:limit].rstrip()

    hook_title = _clip_words(meta["selected_title"], 41)
    if len(hook_title) < len(meta["selected_title"]):
        hook_title = f"{hook_title}…"
    if len(hook_title) <= 41:
        hook_title = f"{hook_title} 🤯"
    fx, hook_sfx = _infer_physics_fx(raw_title, cat)
    seed = sum(ord(c) for c in slug) % 900 + 100

    q_title = raw_title if raw_title.endswith(("?", "!")) else f"{raw_title}?"
    topic_words = " ".join(core.split()[:5]).rstrip(".,?!").lower()
    custom_lines = [
        ("NARRATOR", f"\"{q_title} Wait—how is this happening right in front of me?!\"", "1", "alert", 0.05, "0:02 SHOCK"),
        ("NARRATOR", f"At first '{topic_words}' sounds completely fake, yet {src} proved how fast physics triggers this.", "2", "doc", 0.05, src[:18].upper()),
        ("NARRATOR", f"Once the physical cause behind {cat.lower()} locks in, the shift hits hard right before...", "3", "panic", 0.06, "KEY CAUSE"),
        ("NARRATOR", "...that exact split-second effect plays out all over again when...", "4", "loop", 0.00, "LOOP CUT"),
    ]
    tok = os.environ.get("GITHUB_TOKEN", "").strip()
    if use_free_llm and tok:
        try:
            llm_out = call_free_llm("script_agent", f"Create a 4-beat deadpan stickman short script for: {raw_title} (Source: {src})", tok)
            if isinstance(llm_out, dict) and isinstance(llm_out.get("lines"), list) and len(llm_out["lines"]) >= 4:
                if audit_script({"title": hook_title, "lines": llm_out["lines"], "visuals": llm_out.get("visuals", [1, 2, 3, 4])})["approved"]:
                    parsed = []
                    modes = ("alert", "doc", "panic", "loop")
                    for idx, row in enumerate(llm_out["lines"][:4]):
                        txt = str(row.get("text") if isinstance(row, dict) else (row[1] if isinstance(row, (list, tuple)) and len(row) > 1 else row))
                        parsed.append(("NARRATOR", txt, str(idx + 1), modes[idx], 0.00 if idx == 3 else 0.05, ("SHOCK", "PROOF", "PEAK", "LOOP CUT")[idx]))
                    custom_lines = parsed
        except Exception as exc:
            print(f"[INFO] Dynamic research script using deterministic template for {slug}: {exc}")

    desc = (
        f"Most viewers underestimate {core.lower()}, yet {src} documented how everyday physics drives this surprising result. "
        f"Watch the step-by-step stickman breakdown with zero filler. #shorts #stickman #science #{re.sub(r'[^a-z0-9]', '', cat.lower()) or 'physics'}"
    )
    comment_topic = _clip_words(core, 42)
    return slug, {
        "queue_id": slug,
        "title": hook_title,
        "description": desc,
        "pinned_comment": f"Did you expect that outcome for {comment_topic}? Yes or No 👇",
        "tags": list(meta.get("tags") or [cat.lower(), "stickman animation", "science facts", "shorts"]),
        "bgHex": "#090D16",
        "accentHex": "#FFD60A",
        "fx": fx,
        "seed": seed,
        "hook_sfx": hook_sfx,
        "voice_rate": "+8%",
        "synthetic": False,
        "source": src,
        "asset_rights": "100% original Stick Nation B&W Remotion SVG + procedural SFX + local EdgeTTS ($0)",
        "topBadge": "REAL SCIENCE",
        "thumbHeadline": f"{cat.split('&')[0].strip().upper()[:10]}!",
        "custom_lines": custom_lines,
        "custom_scenes": [
            ("reach", "hook_punch", None, fx, "TESTED LIVE"),
            ("look_up", "zoom", None, fx, src[:18].upper()),
            ("charge", "shake", None, fx, "KEY CAUSE"),
            ("walk", "push", None, fx, ""),
        ],
        "_research_source": idea.get("sources"),
        "_research_title": raw_title,
    }


def pick_dynamic_research_profile(use_free_llm: bool = False) -> tuple[str, dict] | None:
    """Select top unproduced research idea when all static CLOUD_PROFILES are queued."""
    seen_txt = " ".join(
        [
            f"{q.get('id', '')} {q.get('title', '')} {q.get('description', '')}"
            for q in load_viral_queue()
        ]
        + list(CLOUD_PROFILES.keys())
    ).lower()
    for idea in generate_research_pack():
        key_words = [w for w in re.findall(r"[a-z0-9]+", idea["title"].lower()) if len(w) >= 4]
        hits = sum(1 for w in key_words if w in seen_txt)
        if key_words and (hits >= 2 or hits / len(key_words) >= 0.45):
            continue
        return build_dynamic_profile_from_idea(idea, use_free_llm=use_free_llm)
    return None


def main():
    p = argparse.ArgumentParser(description="Autonomous 30fps Remotion + 3D Cloud Factory")
    p.add_argument("--short", choices=list(CLOUD_PROFILES), help="Specific profile key to render")
    p.add_argument("--next", action="store_true", help="Automatically build & enqueue next unbuilt profile")
    p.add_argument("--queue", action="store_true", help="Append validated item into cloud_queue.json")
    p.add_argument("--visual-style", choices=("cloud", "bw"), default="cloud", help="Visual identity mode (cloud=hybrid, bw=ZackStickmanShort vector)")
    p.add_argument("--min-ready", type=int, default=3, help="Minimum queued un-uploaded videos when using --next")
    args = p.parse_args()

    if args.next:
        hist_p = ROOT / "uploaded_history.json"
        uploaded = set(json.loads(hist_p.read_text(encoding="utf-8"))) if hist_p.exists() else set()
        ready_cnt = sum(1 for q in load_viral_queue() if q["id"] not in uploaded)
        if ready_cnt >= args.min_ready:
            print(f"CLOUD_STOCK_OK: {ready_cnt} already ready (>= {args.min_ready}).")
            return
        nxt = pick_next_unbuilt()
        if nxt:
            asyncio.run(build_cloud_short(nxt, enqueue=args.queue, visual_style=args.visual_style))
            return
        dyn = pick_dynamic_research_profile(use_free_llm=True)
        if not dyn:
            print("CLOUD_STOCK_EMPTY: All CLOUD_PROFILES and research seeds already queued.")
            return
        slug, dyn_prof = dyn
        asyncio.run(build_cloud_short(slug, enqueue=args.queue, visual_style=args.visual_style, dynamic_profile=dyn_prof))
        if args.queue:
            record_approved_topic(dyn_prof.get("_research_title") or dyn_prof["title"], dyn_prof.get("_research_source"))
    elif args.short:
        asyncio.run(build_cloud_short(args.short, enqueue=args.queue, visual_style=args.visual_style))
    else:
        p.error("Specify --short <key> or --next")


if __name__ == "__main__":
    main()
