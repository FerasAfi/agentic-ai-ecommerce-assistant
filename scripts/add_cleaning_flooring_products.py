import json
import os

DATA_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "construction_products.json")

new_products = [
  {
    "id": "PROD-201",
    "name": "Prosoco Sure Klean 600 Heavy Duty Mortar & Masonry Cleaner (1 Gallon)",
    "brand": "Prosoco",
    "category": "Commercial Cleaning & Jobsite Prep",
    "price": 38.50,
    "rating": 4.8,
    "review_count": 145,
    "stock": 50,
    "sku": "PSC-SK600-1G",
    "description": "Specially formulated acidic cleaner for new commercial brick, tile, and concrete masonry surfaces. Dissolves stubborn mortar smears, construction dirt, and efflorescence without etching brick faces.",
    "visual_profile": {
      "dominant_colors": ["white", "blue", "yellow"],
      "packaging_type": "chemical_jug",
      "keywords": ["bottle", "jug", "cleaner", "liquid", "prosoco", "plastic container", "handle"]
    },
    "key_specs": {
      "Volume": "1 Gallon (3.78 L)",
      "Dilution Ratio": "4:1 to 6:1 with potable water",
      "Coverage": "Up to 1,000 sq ft per gallon diluted",
      "Target Substrates": "Brick, Unglazed Tile, Structural Concrete, Pavers",
      "Active Chemistry": "Inhibited organic/inorganic acid blend",
      "Odor": "Mild acidic (outdoor / ventilated use required)"
    },
    "features": [
      "Removes mortar smears, efflorescence, and jobsite grime quickly",
      "Buffered formulation prevents bleach-out and burn marks on red brick",
      "Safer alternative to raw unbuffered muriatic acid",
      "Rinses clean with pressure washer or cold water hose"
    ],
    "pros": [
      "Dissolves hardened mortar haze in minutes without scrubbing",
      "Doesn't discolor mortar joints or brick faces",
      "High dilution ratio makes one gallon go a very long way"
    ],
    "cons": [
      "Must wear full PPE (acid-resistant gloves, goggles, respirator)",
      "Cannot be used on polished marble or limestone"
    ],
    "reviews": [
      {
        "author": "Tony B., Commercial Masonry Contractor",
        "rating": 5,
        "verified": True,
        "date": "2026-09-18",
        "title": "Kills mortar haze without bleaching the brick",
        "comment": "Far superior to raw muriatic acid. Cleaned 4,000 sq ft of red brick veneer after a sloppy mortar wash. The efflorescence dissolved right off and left crisp mortar joints."
      },
      {
        "author": "Marcus E., Restoration Specialist",
        "rating": 5,
        "verified": True,
        "date": "2026-10-04",
        "title": "Standard for post-construction cleanup",
        "comment": "Diluted 5 to 1 in a plastic pump sprayer. Dwell time 5 minutes, quick brush, pressure wash rinse. Cut our post-construction cleaning time in half."
      },
      {
        "author": "Brian L., Landscaper & Pavers",
        "rating": 4,
        "verified": True,
        "date": "2026-10-22",
        "title": "Wear gloves and protect glass windows",
        "comment": "Works great on paver efflorescence. Just make sure to cover low-e window glass and plants nearby as acid mist can etch."
      }
    ],
    "qa": [
      {
        "q": "Can I use this indoors on a fireplace?",
        "a": "Only with extreme cross-ventilation. Because it contains acidic chemistry, outdoor or heavily ventilated commercial spaces are recommended."
      },
      {
        "q": "Does it harm plants or landscaping?",
        "a": "Pre-wet and protect all surrounding shrubs and sod with plastic sheeting, and rinse thoroughly with clean water."
      }
    ]
  },
  {
    "id": "PROD-202",
    "name": "Simple Green Crystal Industrial Cleaner & Heavy Degreaser (1 Gallon)",
    "brand": "Simple Green",
    "category": "Commercial Cleaning & Jobsite Prep",
    "price": 24.95,
    "rating": 4.7,
    "review_count": 230,
    "stock": 75,
    "sku": "SG-CRYSTAL-1G",
    "description": "Fragrance-free, color-free industrial strength cleaner engineered for commercial construction jobsites, tool maintenance, and slab oil removal. NSF certified for sensitive post-construction environments.",
    "visual_profile": {
      "dominant_colors": ["clear", "white", "green", "blue"],
      "packaging_type": "chemical_jug",
      "keywords": ["clear jug", "degreaser", "cleaner", "simple green", "bottle", "plastic jug"]
    },
    "key_specs": {
      "Volume": "1 Gallon",
      "Appearance": "Colorless, Unscented Liquid",
      "Flash Point": "Non-flammable",
      "VOC Level": "Meets SCAQMD clean air guidelines",
      "Biodegradable": "Yes",
      "NSF Category": "A1, B1 (food & healthcare compliant)"
    },
    "features": [
      "Cuts heavy equipment hydraulic fluid, grease, and adhesive residue",
      "No artificial fragrances or dyes—leaves zero sticky residue on subfloors",
      "Safe on concrete, stainless steel, vinyl, tools, and rubber hoses",
      "Concentrated formula yields up to 10 gallons of general cleaner"
    ],
    "pros": [
      "Zero chemical perfumes, ideal for occupied hospital/office remodels",
      "Removes oil and tire marks from fresh concrete garage slabs",
      "Non-corrosive to tool bodies and aluminum scaffolding"
    ],
    "cons": [
      "Requires mechanical agitation or scrub brush on deep petroleum stains",
      "Not designed for removing cured epoxy or heavy mortar"
    ],
    "reviews": [
      {
        "author": "Sarah H., Post-Construction Cleaning Lead",
        "rating": 5,
        "verified": True,
        "date": "2026-08-14",
        "title": "Best for commercial tenant turn-overs",
        "comment": "Used in a medical building final handover where fragrances are banned. Lifted tape residue, boot scuffs, and drywall dust haze from sealed concrete without leaving any smell."
      },
      {
        "author": "Edgar M., Equipment Yard Mechanic",
        "rating": 5,
        "verified": True,
        "date": "2026-09-29",
        "title": "Washes grease off skid steers and power trowels",
        "comment": "Spray on concrete equipment before pressure washing. Cuts thick road film and grease without eating wiring harnesses."
      }
    ],
    "qa": [
      {
        "q": "Can I prep concrete floors with this before laying adhesive?",
        "a": "Yes! Simple Green Crystal has no oils or dyes, making it ideal for degreasing subfloors before laying floor adhesive or epoxy."
      }
    ]
  },
  {
    "id": "PROD-203",
    "name": "Ridgid 14 Gal. 6.0 Peak HP Wet/Dry Vac with Certified OSHA HEPA Filtration",
    "brand": "Ridgid",
    "category": "Commercial Cleaning & Jobsite Prep",
    "price": 189.00,
    "rating": 4.9,
    "review_count": 310,
    "stock": 25,
    "sku": "RDG-1400RV-HEPA",
    "description": "Commercial OSHA Table 1 compliant wet/dry vacuum engineered for airborne silica dust extraction, drywall sanding, and concrete floor slurry cleanup. Features 6.0 peak HP motor and 99.97% HEPA certified filter.",
    "visual_profile": {
      "dominant_colors": ["orange", "black", "grey"],
      "packaging_type": "machinery_drum",
      "keywords": ["shop vac", "vacuum", "ridgid", "drum", "orange drum", "hose", "wet dry vac", "wheels"]
    },
    "key_specs": {
      "Motor Power": "6.0 Peak HP",
      "Drum Capacity": "14 Gallons",
      "Air Flow (CFM)": "143 CFM",
      "Filtration": "Certified HEPA (99.97% at 0.3 microns)",
      "OSHA Compliance": "Meets 29 CFR 1926.1153 Table 1 for Respirable Crystalline Silica",
      "Hose Diameter": "2-1/2 inch Tug-A-Long locking hose",
      "Cord Length": "20 ft Commercial Grade"
    },
    "features": [
      "Captures fine drywall dust and masonry silica without clogging",
      "Integrated filter cleaning shaker mechanism extends filter lifespan",
      "Large drain port for fast liquid discharge after wet floor grinding",
      "Heavy duty 360-degree casters roll over cords and framing scrap"
    ],
    "pros": [
      "Zero dust exhaust—keeps indoor air completely clean",
      "Massive suction power for slurry and demolition debris",
      "Passes commercial jobsite OSHA safety inspections"
    ],
    "cons": [
      "Replacement certified HEPA filter cartridges are expensive",
      "Bulky unit takes up significant van/truck bed space"
    ],
    "reviews": [
      {
        "author": "Ken V., Flooring & Concrete Grinder",
        "rating": 5,
        "verified": True,
        "date": "2026-09-12",
        "title": "Passed OSHA inspection on high-rise concrete prep",
        "comment": "Hooked up to my 7-inch diamond cup grinder while prepping slab for vinyl plank. Not a single cloud of silica dust escaped. The HEPA filter seal is air tight."
      },
      {
        "author": "Mike O., Drywall & Remodel Pro",
        "rating": 5,
        "verified": True,
        "date": "2026-10-18",
        "title": "Never going back to standard shop vacs",
        "comment": "Regular shop vac filters blow superfine sheetrock dust right out the exhaust port. This Ridgid HEPA vac traps 100% of it. The 14-gallon capacity holds a whole floor's worth of mess."
      }
    ],
    "qa": [
      {
        "q": "Does this vacuum meet OSHA requirements for concrete grinding?",
        "a": "Yes, when paired with the included HEPA filter and fleece collection bag, it meets OSHA Table 1 requirements for respirable crystalline silica."
      }
    ]
  },
  {
    "id": "PROD-204",
    "name": "Floor Guard Heavy Oil-Based Sweeping Compound (50 lb Drum)",
    "brand": "Floor Guard",
    "category": "Commercial Cleaning & Jobsite Prep",
    "price": 32.00,
    "rating": 4.5,
    "review_count": 88,
    "stock": 40,
    "sku": "FLG-SC50-OIL",
    "description": "Contractor-grade oil-based sawdust sweeping compound designed to trap heavy construction dust, concrete powder, and grit on unfinished concrete slabs and subfloors during rough sweeps.",
    "visual_profile": {
      "dominant_colors": ["red", "brown", "white", "black"],
      "packaging_type": "heavy_drum",
      "keywords": ["drum", "barrel", "sweeping compound", "sawdust", "container", "floor cleaner"]
    },
    "key_specs": {
      "Weight": "50 lbs (22.7 kg)",
      "Base Material": "Kiln-dried hardwood sawdust impregnated with refined mineral oils",
      "Substrate Use": "Unfinished concrete slabs, rough wood subfloors, warehouse floors",
      "Color": "Red / Dark Cedar"
    },
    "features": [
      "Traps abrasive concrete dust and prevents airborne plume while pushing brooms",
      "Covers up to 25,000 square feet per 50 lb drum",
      "Leaves concrete slabs clean and ready for flooring underlayment",
      "Red color clearly shows sweep lines so no areas are missed"
    ],
    "pros": [
      "Stops dust storms when sweeping rough concrete slabs",
      "Economical bulk size for big residential and commercial jobs",
      "Picks up tiny nails, screws, and metal shavings with ease"
    ],
    "cons": [
      "Oil base should NOT be used on finished hardwood, carpet, or porous unsealed marble",
      "50 lb drum is awkward to lift into tall trucks"
    ],
    "reviews": [
      {
        "author": "Bill T., Commercial Superintendent",
        "rating": 5,
        "verified": True,
        "date": "2026-08-20",
        "title": "Mandatory on my jobsites at the end of every day",
        "comment": "Sweeping bare concrete without compound fills the entire structure with clouds of dust. Scatter a shovel full of this, push with a 36-inch broom, and the floor is spotless."
      },
      {
        "author": "Hector C., General Laborer",
        "rating": 4,
        "verified": True,
        "date": "2026-09-15",
        "title": "Works great, remember it's for unfinished floors only",
        "comment": "Great product for rough slabs. Just remember to use wax-based compound if you are sweeping finished hardwood floors."
      }
    ],
    "qa": [
      {
        "q": "Can I use this on luxury vinyl tile or finished wood?",
        "a": "No, oil-based compound can leave an oily film on finished flooring. For finished wood or LVT, use wax-based sweeping compound instead."
      }
    ]
  },
  {
    "id": "PROD-205",
    "name": "Rust-Oleum Heavy Duty Clean & Etch Concrete Prep Solution (1 Gallon)",
    "brand": "Rust-Oleum",
    "category": "Commercial Cleaning & Jobsite Prep",
    "price": 22.98,
    "rating": 4.4,
    "review_count": 120,
    "stock": 60,
    "sku": "ROL-CLEANETCH-1G",
    "description": "Two-in-one chemical cleaner and acid etch solution for bare concrete floors. Removes light grease, opens concrete pores, and creates an anchor profile for epoxy coatings and tile mortars.",
    "visual_profile": {
      "dominant_colors": ["white", "blue", "yellow"],
      "packaging_type": "chemical_jug",
      "keywords": ["bottle", "jug", "rustoleum", "etch", "cleaner", "plastic container"]
    },
    "key_specs": {
      "Volume": "1 Gallon",
      "Coverage": "200 to 250 sq ft per gallon",
      "Composition": "Phosphoric acid blend with specialized surfactants",
      "Dwell Time": "10-15 minutes foaming action",
      "Neutralization": "Rinse thoroughly with clean water until pH is neutral"
    },
    "features": [
      "Cleans and etches in one step to ensure maximum coating adhesion",
      "Low odor compared to traditional muriatic acid",
      "Visible foaming reaction verifies concrete pores are opening",
      "Prevents peeling, flaking, and de-bonding of paints and adhesives"
    ],
    "pros": [
      "Much milder scent and safer to handle than muriatic acid",
      "Foams vigorously so you know it is actively working",
      "Leaves concrete with a uniform 100-grit sandpaper texture"
    ],
    "cons": [
      "Must be neutralized and thoroughly dried before applying moisture-sensitive coatings",
      "Will not etch concrete that has an existing commercial sealant without grinding first"
    ],
    "reviews": [
      {
        "author": "George K., Epoxy Floor Installer",
        "rating": 5,
        "verified": True,
        "date": "2026-07-28",
        "title": "Great profile on bare power-troweled slabs",
        "comment": "Poured slabs are often too slick for epoxy. Clean & Etch opened the pores nicely and gave us the rough profile needed for 100% mechanical adhesion."
      },
      {
        "author": "Sam P., Garage Builder",
        "rating": 4,
        "verified": True,
        "date": "2026-09-02",
        "title": "Good etch, make sure to dry slab completely",
        "comment": "Followed instructions with a stiff bristle broom. Dried with box fans for 48 hours before rolling primer. No peeling after 6 months of vehicle traffic."
      }
    ],
    "qa": [
      {
        "q": "Will this remove existing painted lines or sealer?",
        "a": "No, chemical etch only works on bare concrete. Sealed or painted floors must be mechanically diamond ground."
      }
    ]
  },
  {
    "id": "PROD-206",
    "name": "Mapei Ultraplan 1 Plus Self-Leveling Underlayment (50 lb Bag)",
    "brand": "Mapei",
    "category": "Flooring Installation & Surface Prep",
    "price": 36.90,
    "rating": 4.9,
    "review_count": 215,
    "stock": 80,
    "sku": "MAP-ULTRAPLAN1-50",
    "description": "High-performance, fast-setting, polymer-modified self-leveling cement underlayment. Engineered to level uneven concrete and plywood subfloors from featheredge up to 1-1/2 inches thick before installing tile, LVP, or hardwood.",
    "visual_profile": {
      "dominant_colors": ["white", "blue", "grey"],
      "packaging_type": "cement_bag",
      "keywords": ["bag", "sack", "mapei", "self leveling", "underlayment", "cement sack", "paper bag"]
    },
    "key_specs": {
      "Weight": "50 lbs (22.7 kg) multi-wall moisture-resistant bag",
      "Thickness Range": "1/8\" to 1-1/2\" (up to 5\" with pea gravel aggregate)",
      "Compressive Strength": "4,100 PSI at 28 days",
      "Flow Time / Work Time": "15 minutes at 73°F",
      "Walk on Time": "2 to 3 hours",
      "Install Moisture-Insensitive Flooring": "12 to 16 hours (ceramic/stone tile)",
      "Install Resilient/Hardwood Flooring": "24 to 48 hours"
    },
    "features": [
      "Ultra-fluid consistency flows flat with minimal smoothing needed",
      "Walk on in just 2-3 hours; minimizes jobsite downtime",
      "Polymer modified for exceptional bond strength over concrete and plywood",
      "Compatible with hydronic and electric in-floor radiant heating systems"
    ],
    "pros": [
      "Flattens wavy, dished slabs to laser-perfect tolerances for luxury vinyl",
      "Cures fast enough to walk on and set tile the very next morning",
      "Virtually zero shrinkage cracking"
    ],
    "cons": [
      "Short 15-minute working time—must have team ready with spike roller",
      "Must prime substrate with Mapei Primer T or Primer L first"
    ],
    "reviews": [
      {
        "author": "Derrick S., Hardwood & LVP Contractor",
        "rating": 5,
        "verified": True,
        "date": "2026-08-16",
        "title": "The only self-leveler our crew touches",
        "comment": "Leveling 1,200 sq ft for click-lock vinyl plank. Ultraplan flows out like water and merges seamlessly between bucket pours. The finished slab looked like mirror glass."
      },
      {
        "author": "Julian M., Tile Setter",
        "rating": 5,
        "verified": True,
        "date": "2026-10-11",
        "title": "Encapsulated electric radiant heating wire flawlessly",
        "comment": "Poured 3/8\" over Schluter Ditra-Heat electric heating cables. Dried rock-hard in 3 hours with zero cracks over the heating coils."
      }
    ],
    "qa": [
      {
        "q": "Do I need to prime the subfloor before pouring?",
        "a": "Yes! Always apply Mapei Primer T or Primer L to seal subfloor pores and guarantee maximum adhesion."
      },
      {
        "q": "How much water is added per 50 lb bag?",
        "a": "Add exactly 5.75 to 6.0 quarts of cool, clean water per bag. Do not over-water, as excess water weakens final PSI."
      }
    ]
  },
  {
    "id": "PROD-207",
    "name": "Custom Building Products VersaBond Professional Tile Mortar (50 lb Thinset)",
    "brand": "Custom Building Products",
    "category": "Flooring Installation & Surface Prep",
    "price": 19.85,
    "rating": 4.7,
    "review_count": 480,
    "stock": 120,
    "sku": "CBP-VERSABOND-50",
    "description": "Professional polymer-modified thin-set mortar engineered for installing ceramic, porcelain, mosaic, and quarry tile over concrete, cement backerboard, and exterior grade plywood subfloors.",
    "visual_profile": {
      "dominant_colors": ["white", "green", "black", "grey"],
      "packaging_type": "cement_bag",
      "keywords": ["bag", "sack", "thinset", "mortar", "versabond", "tile glue", "paper bag"]
    },
    "key_specs": {
      "Weight": "50 lbs (22.7 kg)",
      "Color": "Gray (also available in White for translucent tiles)",
      "Standards": "Exceeds ANSI A118.4 and ANSI A118.11 specifications",
      "Pot Life": "4 hours",
      "Open Time": "20 to 25 minutes",
      "Coverage": "Approx. 85-95 sq ft with 1/4\" x 1/4\" square notch trowel",
      "Cure Time": "Grout after 24 hours"
    },
    "features": [
      "Polymer modified—mixes with water only, no costly latex additives needed",
      "Superior bond strength resists tile slippage and thermal shock",
      "Approved for wet areas including curbless showers and exterior patios",
      "Creamy, buttery consistency spreads smoothly with notched trowels"
    ],
    "pros": [
      "Incredible value for an ANSI A118.4/A118.11 polymer modified thinset",
      "Sticks heavy 12x24 porcelain floor tiles without sag or hollow spots",
      "Generous pot life allows laying tile steadily all morning"
    ],
    "cons": [
      "Not recommended for large heavy tiles over 15\" on walls (use Large Format Mortar for walls)",
      "Dusty when mixing—wear a N95/P100 respirator"
    ],
    "reviews": [
      {
        "author": "Rafael D., Master Tile Craftsman",
        "rating": 5,
        "verified": True,
        "date": "2026-07-25",
        "title": "Everyday commercial workhorse mortar",
        "comment": "Set thousands of feet of porcelain tile over Durock cement board and uncoupling membrane. VersaBond holds like iron once cured. Buttering consistency is perfect."
      },
      {
        "author": "Corey T., Bathroom Renovation Pro",
        "rating": 5,
        "verified": True,
        "date": "2026-09-08",
        "title": "Never had a loose or hollow tile",
        "comment": "Mix to a creamy peanut butter texture and comb ridges in straight lines. 100% mortar coverage on 12x24 tiles with back-buttering."
      }
    ],
    "qa": [
      {
        "q": "Can VersaBond be used over plywood subfloors?",
        "a": "Yes, it meets ANSI A118.11 for direct bond to exterior glue plywood subfloors in dry residential interior applications."
      }
    ]
  },
  {
    "id": "PROD-208",
    "name": "Roberts 10-600 13\" Multi-Floor Vinyl Plank & Laminate Cutter",
    "brand": "Roberts",
    "category": "Flooring Installation & Surface Prep",
    "price": 69.99,
    "rating": 4.8,
    "review_count": 350,
    "stock": 35,
    "sku": "ROB-10600",
    "description": "Heavy-duty guillotine cutter designed for fast, 100% dust-free and silent cutting of vinyl plank (LVP/LVT), laminate, engineered wood, and siding up to 13 inches wide and 16mm thick. No cords or electricity needed.",
    "visual_profile": {
      "dominant_colors": ["yellow", "black", "steel", "silver"],
      "packaging_type": "hand_tool_cutter",
      "keywords": ["laminate cutter", "vinyl cutter", "guillotine", "blade", "lever", "roberts", "table", "cutter"]
    },
    "key_specs": {
      "Max Cut Width": "13 inches (330 mm)",
      "Max Material Thickness": "16 mm (5/8 inch)",
      "Angle Cuts": "0° to 45° adjustable guide",
      "Blade Type": "Replaceable 4mm thick resharpenable tungsten steel blade",
      "Weight": "14.3 lbs",
      "Noise Level": "0 dB (completely silent)"
    },
    "features": [
      "Zero airborne sawdust or silica dust—safely cut inside finished rooms",
      "Silent lever mechanism allows late-night installation in occupied apartments",
      "Long ergonomic handle provides huge leverage for effortless chops",
      "Miter guide locks at 45 degrees for custom herringbone and diagonal floors"
    ],
    "pros": [
      "Cuts flooring right where you are kneeling without walking outside to a chop saw",
      "Saves hours of cleanup since there is zero sawdust",
      "Cuts dense SPC rigid core vinyl planks cleanly without splintering wear layer"
    ],
    "cons": [
      "Cannot rip boards lengthwise (cross-cuts and angle cuts only; use jigsaw for rips)",
      "Blade must be kept sharp when cutting tough high-wear laminate"
    ],
    "reviews": [
      {
        "author": "Kyle J., Flooring Installer",
        "rating": 5,
        "verified": True,
        "date": "2026-08-30",
        "title": "Doubled my daily square footage output",
        "comment": "No more running up and down 3 flights of stairs to the chopsaw in the garage. Keep this right next to you on the subfloor. One push of the handle gives a clean factory cut."
      },
      {
        "author": "Anthony R., Apartment Maintenance Supervisor",
        "rating": 5,
        "verified": True,
        "date": "2026-10-06",
        "title": "Silent cuts in occupied condo buildings",
        "comment": "Replaced carpet with LVP in high-rise condos without waking neighbors or setting off smoke/dust alarms. Paid for itself on unit #1."
      }
    ],
    "qa": [
      {
        "q": "Can this cutter cut SPC stone plastic composite vinyl?",
        "a": "Yes! The 4mm tungsten blade handles dense SPC rigid core, WPC, standard vinyl, and laminate up to 16mm thickness."
      }
    ]
  },
  {
    "id": "PROD-209",
    "name": "Bostik Best Urethane Wood & Parquet Flooring Adhesive (4 Gallon Pail)",
    "brand": "Bostik",
    "category": "Flooring Installation & Surface Prep",
    "price": 145.00,
    "rating": 4.8,
    "review_count": 110,
    "stock": 28,
    "sku": "BST-BEST-4G",
    "description": "High-performance one-part moisture-cure urethane wood flooring adhesive. Engineered to bond solid, engineered hardwood, bamboo, and parquet flooring to concrete and plywood, with built-in crack bridging and sound abatement.",
    "visual_profile": {
      "dominant_colors": ["blue", "white", "black"],
      "packaging_type": "heavy_pail",
      "keywords": ["bucket", "pail", "bostik", "adhesive", "glue", "blue pail", "plastic bucket"]
    },
    "key_specs": {
      "Volume": "4 Gallons (15.1 L)",
      "Chemistry": "Elastomeric Moisture-Curing Polyurethane",
      "Open Time": "60 to 90 minutes",
      "Coverage": "Up to 180 sq ft per pail (depending on trowel notch)",
      "VOC Content": "Low VOC, LEED qualified",
      "Moisture Vapor Protection": "Up to 12 lbs MVER / 85% RH"
    },
    "features": [
      "Permanent elastomeric bond expands and contracts with seasonal wood movement",
      "Superior green grab holds long wide-plank hardwood boards down flat",
      "Anti-fracture membrane bridges subfloor shrinkage cracks up to 1/8 inch",
      "Easy clean formula when using Bostik Ultimate Adhesive Remover"
    ],
    "pros": [
      "The undisputed gold standard adhesive for wide-plank engineered and solid oak",
      "Flexible rubber-like bond prevents hollow sound and board popping",
      "Excellent moisture vapor suppression from concrete slabs"
    ],
    "cons": [
      "Must clean off wood surface immediately before cure or it is very tough to remove",
      "Heavy 55 lb pail requires strong arm to tote"
    ],
    "reviews": [
      {
        "author": "Nils G., Custom Hardwood Specialist",
        "rating": 5,
        "verified": True,
        "date": "2026-09-01",
        "title": "Installed 3,000 sq ft of 7-inch French oak over slab",
        "comment": "Wide plank solid oak on a concrete slab will cup and lift if you use cheap glue. Bostik Best grips like a vise and stays flexible for decades. Never had a single callback."
      },
      {
        "author": "Aaron B., Luxury Builder",
        "rating": 5,
        "verified": True,
        "date": "2026-10-14",
        "title": "High initial grab holds bowed boards down",
        "comment": "The wet suction grab is phenomenal. Even slightly bowed boards stay glued down tight without weighting them with concrete blocks."
      }
    ],
    "qa": [
      {
        "q": "What happens if glue gets on the finished face of the hardwood?",
        "a": "Wipe it off immediately using Bostik Ultimate Adhesive Remover towels while wet. Do not let urethane adhesive fully cure on prefinished wood surfaces."
      }
    ]
  },
  {
    "id": "PROD-210",
    "name": "Marshalltown 1/2\" x 1/2\" Square Notch Pro Stainless Flooring Trowel",
    "brand": "Marshalltown",
    "category": "Flooring Installation & Surface Prep",
    "price": 27.50,
    "rating": 4.9,
    "review_count": 195,
    "stock": 65,
    "sku": "MSH-19154-12X12",
    "description": "Contractor-grade heavy duty stainless steel square notch trowel engineered for large format tile mortars and thick-bed flooring adhesives. Features DuraSoft handle and hardened aluminum mounting shank.",
    "visual_profile": {
      "dominant_colors": ["silver", "yellow", "black", "steel"],
      "packaging_type": "hand_tool_trowel",
      "keywords": ["trowel", "notched trowel", "marshalltown", "blade", "stainless steel", "handle", "hand tool"]
    },
    "key_specs": {
      "Notch Size": "1/2 inch x 1/2 inch x 1/2 inch Square Notch",
      "Blade Material": "Hardened and tempered stainless steel (rust proof)",
      "Blade Dimensions": "11 inch x 4-1/2 inch",
      "Handle Type": "Resilient DuraSoft grip with finger guard",
      "Mounting": "Cast aluminum alloy shank riveted to blade",
      "Country of Origin": "USA"
    },
    "features": [
      "Stainless steel blade will never rust even when left wet overnight",
      "Provides ideal 1/2\" mortar ridge height for large format 12x24 and 24x48 floor tiles",
      "DuraSoft ergonomic handle reduces hand fatigue during 1,000+ sq ft spread days",
      "Beveled notch edges comb mortar smoothly without dragging"
    ],
    "pros": [
      "Will not rust, pitting or dulling like cheaper carbon steel trowels",
      "DuraSoft grip is the most comfortable handle on the market",
      "Delivers consistent 90%+ mortar coverage on large format floor tile"
    ],
    "cons": [
      "1/2 x 1/2 notch spreads a lot of mortar—not for small mosaic or subway wall tile",
      "Slightly heavier than standard carbon steel"
    ],
    "reviews": [
      {
        "author": "Marco F., Commercial Tile Setter",
        "rating": 5,
        "verified": True,
        "date": "2026-08-11",
        "title": "Stainless is worth every extra dollar",
        "comment": "Carbon steel trowels rust in the bucket overnight and leave brown streaks in your mortar. This Marshalltown cleans off with a hose and stays shiny and sharp forever."
      },
      {
        "author": "Dave W., Flooring Pro",
        "rating": 5,
        "verified": True,
        "date": "2026-09-27",
        "title": "Essential for 12x24 porcelain floor tiles",
        "comment": "You cannot get proper collapse and coverage on big floor tiles with a 1/4 inch trowel. This 1/2 inch notch lays down uniform ridges that collapse completely when walked on."
      }
    ],
    "qa": [
      {
        "q": "What size tile is this 1/2 x 1/2 notch trowel designed for?",
        "a": "It is engineered for large format tiles with any edge 15 inches or greater (such as 12x24, 24x24, or 24x48 inch tiles) to guarantee proper mortar bed collapse."
      }
    ]
  }
]

with open(DATA_FILE, "r", encoding="utf-8") as f:
    existing = json.load(f)

existing_ids = {p["id"] for p in existing}
added = 0
for np in new_products:
    if np["id"] not in existing_ids:
        existing.append(np)
        added += 1

with open(DATA_FILE, "w", encoding="utf-8") as f:
    json.dump(existing, f, indent=2)

print(f"Successfully added {added} new products. Total catalog size: {len(existing)}")
