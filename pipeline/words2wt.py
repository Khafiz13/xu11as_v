#!/usr/bin/env python3
"""words.json (ElevenLabs media.words list, or {"words":[...]}) -> out/wt.json [[start,end,text],...] (drops [tags])."""
import json, sys
w = json.load(open(sys.argv[1])); w = w.get('words', w) if isinstance(w, dict) else w
json.dump([[x['start'], x['end'], x['text']] for x in w if x.get('type', 'word') == 'word' and not x['text'].startswith('[')], open(sys.argv[2], 'w'))
