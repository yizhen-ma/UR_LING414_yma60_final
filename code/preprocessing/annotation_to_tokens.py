import csv, parselmouth, os, shutil, tgt, re

RAW_DATA_DIR = "data/raw"
OUTPUT_DIR = "data/processed"
data_files = os.listdir(RAW_DATA_DIR)

syl_id_pattern = r"[sz]\d{4}"
tokens = []
syl_from_data = {}
speaker_code = "L__"
for filename in data_files:
    if "TextGrid" in filename:
        relative_path = RAW_DATA_DIR + "/" + filename
        tg = tgt.io.read_textgrid(relative_path)

        ## Find rhyme tier (point) and def_syl tier (interval)
        rhyme_tier = []
        def_tier = []
        for idx, name in enumerate(tg.get_tier_names()):
            if name.__contains__("def-syl"):
                def_tier = tg.get_tier_by_name(name)
                speaker_code = name.split("-")[-1]
                print(f"file {filename}'s speaker: {speaker_code}")
            elif name.__contains__("rhyme"):
                rhyme_tier = tg.get_tier_by_name(name)

        for interval in def_tier.intervals:
            text = interval.text.strip()
            if re.fullmatch(syl_id_pattern, text) != None:
                # exclude point annotation at the interval end time
                syl_s_time  = interval.start_time + 0.0001
                # include point annotation at the interval end time
                syl_e_time = interval.end_time + 0.0001
                points = rhyme_tier.get_annotations_between_timepoints(syl_s_time, syl_e_time)
                # if the points on rhyme tier are not 's' and 'e' in that order, skip
                #if text == "z0012" and speaker_code == "LXG":
                #    print(points)
                if len(points) < 2:
                    continue
                start_point = end_point = None
                for p in points:
                    if p.text.strip() == "s":
                        start_point = p
                    elif p.text.strip() == "e":
                        end_point = p
                if start_point == None or end_point == None:
                    continue
                
                # this token's rhyme duration:
                dur = end_point.time - start_point.time
                token = {"duration": dur, "speaker": speaker_code, "syllable-id": text, "filename": filename}
                if text not in syl_from_data:
                    syl_from_data[text] = [token]
                else:
                    syl_from_data[text].append(token)
                tokens.append(token)

print(len(tokens))
print(len(syl_from_data.keys()))


# Read syllable information from syllable_table.csv
syllable_dictionary = {}
with open(f"{RAW_DATA_DIR}/syllable_table.csv", 'r', encoding="utf-8") as f:
    csvreader = csv.reader(f)
    for row in csvreader:
        if len(row[2].strip()) == 0 or len(row[3].strip()) == 0:
            continue
        checkedness = 0
        if row[0][0] == "z":
            checkedness = 1
        syllable_dictionary[row[0]] = {"character": row[1], "tone": row[2], "coda": row[3], "checkedness": checkedness}


# write out data to "data/processed/rhyme_durations.csv"
os.makedirs(OUTPUT_DIR, exist_ok=True)
with open(f"{OUTPUT_DIR}/rhyme_durations.csv", 'w', encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, ["duration","speaker","syllable-id","filename","tone","coda","checkedness","character"])
    writer.writeheader()
    # Correspond durations from data to syllable_dictionary
    for r in tokens:
        try:
            r["tone"] = syllable_dictionary[r["syllable-id"]]["tone"]
            r["coda"] = syllable_dictionary[r["syllable-id"]]["coda"]
        # If corresponding syllable in syllable_table.csv lack coda or tone information, skip
        except KeyError:
            continue
        r["checkedness"] = syllable_dictionary[r["syllable-id"]]["checkedness"]
        r["character"] = syllable_dictionary[r["syllable-id"]]["character"]
        writer.writerow(r)

#print(syllable_dictionary.keys())