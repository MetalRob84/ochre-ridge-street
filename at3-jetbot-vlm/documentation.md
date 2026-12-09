# OCHRE RIDGE LITHIUM MINE — JETBOT VLM PIPELINE 

AT3 Documentation 

Student: Robert Street Date: 09/12/26 

## 1. Pipeline Overview (what it does, inputs, outputs) 

Purpose. 

The JetBot acts as a mobile inspection robot on a miniature mine road. It combines three layers of perception: (1) fast on-board neural networks for collision avoidance and road following, (2) a slower vision-language model (LLaVA) on a workstation that audits each camera frame, and (3) an NLP stage that converts the free-text scene description into structured entities. 

### Inputs 

- 224×224 camera frame from the JetBot camera (Camera.instance(width=224, height=224)). 

- Two TensorRT-optimised models on the JetBot: best_model_trt.pth (collision / blocked classifier) and best_steering_model_xy_trt.pth (road following). 

- Two fixed prompts: an audit prompt (is a yellow rubber duck visible? YES/NO) and a description prompt (describe the objects on the road, particularly a yellow rubber duck or green bag, in one short sentence). 

### Outputs 

   - Blocked probability (float, 4 d.p.) 

   - LLaVA verdict (BLOCKED / FREE / None) 

   - Scene description (string) 

   - Extracted entities (JSON list, or None on failure) 

   - Combined LLaVA latency (audit + description, seconds) 

## 2. System Architecture 
<img width="1501" height="154" alt="Screenshot_20261209_115352" src="https://github.com/user-attachments/assets/5ef8888e-c7a0-4578-8f39-aec191747997" />

## 3. VLM Configuration

|Model|llava:7b<br>Two single-|Served by Ollama at /api/generate; stream:<br>False, temperature: 0 for repeatable answers|
|---|---|---|
|Prompt strategy|purpose<br>prompts|Include your final prompt|
|Classifier threshold|THRESHOLD =<br>0.4|Applies to the on-board blocked probability. In<br>the live-demo notebook the robot stops when<br>probability<br>0.4. A value below 0.5 favours<br>≥<br>caution: borderline frames are treated as<br>blocked, trading some false stops for fewer<br>missed obstacles.|
|Inference time per<br>frame|0.57 sec|HTTP round-trip including LLaVA processing|
|Frames per minute|34 fpm|0.57  * 60 = 34|



## 4. NER Configuration 

|Entity type|Patterns|Matching rule|
|---|---|---|
|EQUIPMENT<br>MINE_LOCATION <br>HAZARD|Equipment IDs: letters, a dash, then<br>digits (e.g. "HT-204")<br> <sup>shaft + number; zone + single</sup><br>capital letter; sump + number<br>methane; gas leak; roof fall|One token, regex ^[A-Z]+-\d+ on<br>the exact text (uppercase only)<br>Token patterns on lower-cased<br>text; the number or letter must<br>be a digit or one capital ("Shaft<br>3", "Zone B", "Sump 2")<br>Token patterns on lower-cased<br>text, exact words|
|PERSONNEL|technician; engineer; supervisor|Single-token match on lower-<br>cased text|



## 5. Data Classification and Security 

Document which classification applies to each output type. Document where data is stored and who has access. 

|Output type|Classification|Stored where|Who has<br>access|
|---|---|---|---|
||TRAINING —|In at3_pipeline.py: memory only on the||
|Raw camera<br>frames|UNRESTRICTED on<br>the practice track;<br>OPERATIONAL —<br>RESTRICTED if<br>captured at the<br>mine|JetBot, transmitted to the workstation,<br>held by Ollama for inference. In the<br>notebooks: also written to disk as PNGs<br>(latency-frames/) and sent to the<br>workstation /receive endpoint, where<br>[the receiver may save them]|JetBot<br>operator;<br>workstatio<br>n admin|
|Blocked|Same as operating|Printed to console; not persisted|Operator|



|probability /<br>LLaVA verdict|context|||
|---|---|---|---|
|Scene<br>descriptions|Same as operating<br>context|Console; sent to spaCy server|Operator|
|Extracted<br>entities / field<br>report JSON|OPERATIONAL —<br>RESTRICTED when<br>from the mine site|[Path or database]|Named<br>roles|
|Model weights<br>(.pth)|RESTRICTED|JetBot filesystem|Developers|



## 6. Coreference Implementation 

### Describe your InspectionTracker approach. 

The tracker keeps a rolling record of entities seen in recent frames or reports (e.g. the last mentioned HAZARD and its location). When a new description uses a pronoun or definite reference ("it", "the duck", "the same object"), the tracker resolves it to the most recently mentioned compatible entity type, and updates its state when a new entity is extracted. 

What are its limitations? 

- Recency heuristics fail when two similar objects appear (two ducks, two bags), so "it" may resolve to the wrong one. 

- It works on text only, with no visual identity, so it cannot tell whether the duck in frame 7 is the same duck as in frame 5 once the robot has moved. 

- It depends on LLaVA's wording, which varies between frames when the scene changes, even at temperature 0. 

- State is lost when the script restarts, and removal of an object is not handled. 

### What would a production system use instead? 

What production would use. A trained coreference model for text, combined with visual object tracking and re-identification (consistent object IDs from detection plus position/odometry) and a persistent database of inspection records, so identity comes from sensor data and not only from language. 

## 7. Sample Output 

Include one complete field report JSON from your run, showing all fields populated. 

{ 

"result": { 

"duck_present": true, 

"confidence": 0.9,

"description": "A yellow rubber duck on a table." 

},

"round_trip_s": 0.57,

"server_total_s": 0.57, 

"server_load_s": 0.0, 

"server_eval_s": 0.544

} 

## 8. Known Limitations 

At least three. Be specific. Include the correct/incorrect results from your audit marking table and what LLaVA cannot catch. 

1. LLaVA 7B is unreliable on small or ambiguous objects. A prompt asking for a yellow rubber duck can return YES for any yellow object or NO for a partly occluded or off-angle duck, and the description can hallucinate objects. Temperature 0 makes answers repeatable, not correct. It cannot report distance, size, or whether an object is on the robot's path, and cannot judge safety or severity. 

1. Latency and throughput. Two sequential LLaVA calls per frame plus a spaCy call and a 3 s sleep gives only a few frames per minute. The robot would travel a long way between audits, so LLaVA cannot be used for real-time avoidance; that is why the on-board model exists. 

1. Network dependency and security. No authentication, no encryption, hard-coded IPs. If the workstation is down, the audit and NER silently return None. The 5 s spaCy timeout may fail under load. 

|Frame / scene|Ground<br>truth|LLaVA<br>verdict|Correct?|
|---|---|---|---|
|duck on road|BLOCKED|BLOCKED|yes|
|empty road|FREE|FREE|yes|
|green bag only|FREE|BLOCKED|no|
|duck partly hidden|BLOCKED|BLOCKED|yes|



