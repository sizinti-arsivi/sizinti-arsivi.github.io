// The player on article pages that have a recording (src/lib/components/Listen.svelte). Plain script: the
// site ships no framework JavaScript, and only these pages load this file.
const SPEEDS = [1, 1.25, 1.5, 0.75];

function clock(s) {
	const t = Math.floor(s);
	return `${Math.floor(t / 60)}:${String(t % 60).padStart(2, '0')}`;
}

for (const box of document.querySelectorAll('.listen[data-seconds]')) {
	const audio = box.querySelector('audio');
	const slider = box.querySelector('input');
	const play = box.querySelector('.play');
	const speed = box.querySelector('.speed');
	const { title } = box.dataset;
	let dragging = false;

	const total = () => (Number.isFinite(audio.duration) ? audio.duration : Number(box.dataset.seconds));

	function show(time) {
		slider.max = Math.floor(total());
		slider.value = time;
		slider.style.setProperty('--done', `${(time / total()) * 100}%`);
		const text = `${clock(time)} / ${clock(total())}`;
		slider.setAttribute('aria-valuetext', text);
		box.querySelector('.clock').textContent = text;
	}

	function seek(time) {
		audio.currentTime = Math.min(total(), Math.max(0, time));
		show(audio.currentTime);
	}

	function fail() {
		box.classList.remove('playing');
		box.querySelector('.failed').hidden = false;
	}

	play.addEventListener('click', () => {
		box.classList.add('started');
		if (!audio.paused) return audio.pause();
		if (audio.error) audio.load(); // try again after a lost connection
		box.querySelector('.failed').hidden = true;
		audio.play().catch((e) => e.name !== 'AbortError' && fail());
	});
	audio.addEventListener('play', () => {
		box.classList.add('playing');
		play.setAttribute('aria-label', 'Duraklat');
		// Title and controls on the phone's lock screen.
		if ('mediaSession' in navigator) {
			navigator.mediaSession.metadata = new MediaMetadata({ title, artist: 'Sızıntı', album: box.dataset.issue });
			navigator.mediaSession.setActionHandler('seekbackward', () => seek(audio.currentTime - 15));
			navigator.mediaSession.setActionHandler('seekforward', () => seek(audio.currentTime + 15));
		}
	});
	audio.addEventListener('pause', () => {
		box.classList.remove('playing');
		play.setAttribute('aria-label', `Dinle: ${title}`);
	});
	audio.addEventListener('timeupdate', () => dragging || show(audio.currentTime));
	audio.addEventListener('loadedmetadata', () => show(audio.currentTime));
	audio.addEventListener('error', () => box.classList.contains('started') && fail());

	// While the knob is dragged only the clock follows; the recording jumps when it is let go.
	slider.addEventListener('input', () => {
		dragging = true;
		show(Number(slider.value));
	});
	slider.addEventListener('change', () => {
		dragging = false;
		seek(Number(slider.value));
	});
	box.querySelector('.back').addEventListener('click', () => seek(audio.currentTime - 15));
	speed.addEventListener('click', () => {
		audio.playbackRate = SPEEDS[(SPEEDS.indexOf(audio.playbackRate) + 1) % SPEEDS.length];
		const text = String(audio.playbackRate).replace('.', ',');
		speed.textContent = `${text}×`;
		speed.setAttribute('aria-label', `Hız: ${text}`);
	});
	show(0);
}
