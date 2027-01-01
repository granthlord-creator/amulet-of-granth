// Plays sound effects on the browser's own audio thread, so they start at once.
// Python reaches it through WebEffectsPlayer. Music still goes through pygame's mixer.
export class Effects {
  constructor(FS) {
    this.FS = FS;
    this.context = new AudioContext({ latencyHint: "interactive" });
    this.sounds = [];
  }

  // Browsers keep audio paused until the player clicks, and phones may pause it again later.
  wake() {
    if (this.context.state !== "running") {
      this.context.resume().catch((error) => console.warn("Sound is still paused:", error));
    }
  }

  // The number of a recording, which can be played once the browser has decoded it.
  load(path) {
    const sound = this.sounds.push(null) - 1;
    this.context.decodeAudioData(this.FS.readFile(path).buffer).then(
      (buffer) => { this.sounds[sound] = buffer; },
      (error) => console.warn(`${path} could not be decoded:`, error));
    return sound;
  }

  // The number of a sound made in Python: a numpy array with one row per ear.
  add(samples, rate) {
    const rows = samples.toJs();
    const buffer = this.context.createBuffer(rows.length, rows[0].length, rate);
    rows.forEach((row, ear) => buffer.copyToChannel(row, ear));
    return this.sounds.push(buffer) - 1;
  }

  play(sound, left, right) {
    const { context } = this;
    const buffer = this.sounds[sound];
    if (context.state !== "running") {
      this.wake();
      return false; // Otherwise every missed sound would play at once later.
    }
    if (!buffer) return false;
    const source = new AudioBufferSourceNode(context, { buffer });
    // One volume per ear, like pygame. The first node turns mono recordings into stereo.
    const stereo = new GainNode(context, { channelCount: 2, channelCountMode: "explicit" });
    const split = new ChannelSplitterNode(context, { numberOfOutputs: 2 });
    const merge = new ChannelMergerNode(context, { numberOfInputs: 2 });
    source.connect(stereo).connect(split);
    [left, right].forEach((gain, ear) => {
      split.connect(new GainNode(context, { gain }), ear).connect(merge, 0, ear);
    });
    merge.connect(context.destination);
    source.start();
    return true;
  }

  stop() {
    this.context.close();
  }
}
