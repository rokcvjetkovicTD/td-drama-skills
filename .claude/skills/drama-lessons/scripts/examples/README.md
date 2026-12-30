# Examples from earlier ads

Scripts written for one ad (pace passes, music, sound preparation, a shot list) that worked and are kept as models.
Copy one into the ad folder, change its clip names, times and files, and run the copy there; they are not general
tools. The reference files name them where they help (process.md 7).
- `intro_join_example.py`: a new intro in front of a finished ad's unchanged body (L599): captions in the body's own style timed on the
  words heard, the join's white glare on the intro's last frames, the body from its first frame with picture and sound as
  they are; the measured values of C20_DANCE_EN stand in it (process.md 5).

- `intro_sound_example.py`: the sound of such an intro without ElevenLabs: the finished ad's own music as a beat loop and as an evened stem laid in pieces (loud stretches in the wordless gaps), a laid laugh, the levels measured in the finished ad; checked with sound_tags.py.
- `mix_film_music_example.py`: music under a whole film whose voices, own sounds and rooms are approved (C20_NEIGHBOUR_EN
  v12): the lock's own sound rebuilt without the AAC step and proved, the voice's times from its energy, the cue sheet as a
  level curve, the 15 dB floor read only while a voice sounds, a low hit made in the key, one gain (process.md 7).
- `finish_master_example.py`, `finish_film_example.py`, `label_check_example.py`: the final of a 9 minute film from its lossless parts:
  the captions on the film's clock, the proof against the approved cut, one grade, the labels, one encode, each label's strength
  on the finished file (C20_GIFTTAG_EN; tools.md, The final and its package).
- `call_window_example.py`: the listener's small window over a video call, cut from the silent moments of both callers' clips: a transparent layer, the
  lossless picture with it, the proof that nothing else changed (L678).
- `recipe_layers_example.py`: the editor's recipe (td_edit) in layers: picture with voices, music, effects, captions, time labels, from the final
  mix and the parts' stems (C20_GIFTTAG_EN; tools.md, Submitting to Command Center).
- `pack_cc_example.py`, `pack_check_example.py`: Command Center's shot list and package.zip, and the proof that both are true.
- `mk_tick_example.py`: a wind-up alarm clock's ticking from nothing, every tick at a given second (on the eighth notes of the
  music), checked with the AudioSet classifier (C20_GIFTTAG_EN ending; tools.md, Overlays and inserts).
- `shots_by_picture_example.py`: which generated clip and which of its frames stands behind every shot of a finished film, found by picture (12463 frames
  against 89 clips in under a minute); the start of the shot list and of the package (C20_NEIGHBOUR_EN; tools.md, Submitting to Command Center).
- `recipe_prove_example.py`: the recipe's clean picture with its .ass burned on, compared with the film frame by frame: names every frame whose caption differs.
