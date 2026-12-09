"""Photo queries for Wikimedia Commons. Key = slide asset id (or 'T<day>' title hero, 'C<day>-<slide idx>' for asset-less concept slides).
Photos are *analogies* (real-world pictures of the idea), never screenshots of the software. Credits are written to assets/photos/CREDITS.md."""
Q = {
 "T1":"railway junction aerial","T2":"motorway interchange aerial","T3":"archive shelves library","T4":"workshop tools wall","T5":"river stream flowing water","T6":"laboratory testing equipment","T7":"newsroom journalists",
 "D1-roadmap":"hiking trail signpost","I1-01_cyoa":"open book on table","D1-01_agent_loop":"roundabout traffic aerial","D1-02_chain_vs_graph":"railway points switch tracks","D1-03_usecases":"call centre operators headsets",
 "D1-04_stack":"stacked shipping containers","I1-02_whiteboard":"whiteboard meeting office","D1-05_state_box":"filing cabinet drawers","I1-03_workers_belts":"factory conveyor belt","D1-06_anatomy":"subway map station",
 "D1-07_transition":"staircase steps","I1-04_compile":"architect blueprint","D1-08_compile":"safety inspection checklist","D1-09_mermaid":"city street map","D1-10_messages":"mailbox letters",
 "I2-01_signs":"road signpost junction","D2-01_router":"traffic light intersection","I2-02_notebook":"shopping list paper","D2-02_reducer":"river confluence two rivers meet","D2-03_command":"relay race baton",
 "I2-03_helpers":"office team brainstorming sticky notes","D2-04_send":"river delta aerial","D2-05_loop":"running track athletics","D2-06_retry":"spare tire","D2-07_research":"library reading room",
 "I3-01_savegame":"video game console controller","D3-01_checkpointer":"safe deposit boxes","D3-02_history":"tree rings cross section","D3-03_sqlite":"archive boxes storage","I3-02_diary":"handwritten diary journal",
 "D3-04_store":"warehouse shelves","I3-03_pause":"stop sign","D3-06_rerun":"pencil eraser","D3-07_crash":"backup generator","D3-08_assistant":"approved rubber stamp document",
 "I4-01_toolbox":"toolbox open tools","D4-01_tool_schema":"price tag label","D4-02_react":"The Thinker Rodin sculpture","D4-03_toolerr":"mechanic engine repair garage","D4-04_create_agent":"industrial robot arm assembly",
 "I4-02_departments":"open plan office","D4-05_subgraph":"matryoshka nesting dolls","D4-06_handoff":"relay baton handoff","I4-03_manager":"orchestra conductor","D4-07_supervisor":"air traffic control tower","D4-08_team":"group of people around meeting table",
 "I5-01_tap":"water tap faucet","D5-01_modes":"radio dial tuner","D5-02_v2":"standard shipping container","D5-03_tokens":"scrabble tiles letters","I5-02_radio":"vintage radio","I5-03_waiters":"waiter restaurant serving",
 "D5-04_async":"juggler juggling balls","D5-05_api":"telephone switchboard","D5-06_sse":"stock ticker","D5-07_checklist":"cockpit pilot checklist",
 "I6-01_flight":"flight data recorder","D6-02_trace":"footprints trail","D6-01_pyramid":"pyramid giza","C6-9":"quality control inspection","C6-10":"crash test","I6-02_report":"school exam paper",
 "D6-03_gate":"toll gate barrier","D6-04_repair":"darning sock mending","I6-03_gloves":"letter envelope","D6-05_defense":"castle moat walls","D6-06_loop":"bicycle repair",
 "I7-01_newsroom":"newsroom","D7-01_arch":"construction site blueprint","D7-02_separation":"crime scene evidence markers","D7-03_failure":"lifeboat","C7-1":"researcher library","C7-17":"pile of papers documents",
 "C7-18":"magnifying glass document","D7-04_api":"server room","D7-05_eval":"balance scales","C7-22":"padlock","C7-23":"graduation ceremony",
}
