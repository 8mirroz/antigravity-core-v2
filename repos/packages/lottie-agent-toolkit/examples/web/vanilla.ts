import { DotLottie } from '@lottiefiles/dotlottie-web';

DotLottie.preload();

const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const canvas = document.querySelector<HTMLCanvasElement>('#lottie-canvas');

if (!canvas) throw new Error('Missing #lottie-canvas');

const player = new DotLottie({
  canvas,
  src: '/assets/lottie/hero.lottie',
  autoplay: !reduceMotion,
  loop: !reduceMotion,
  stateMachineConfig: {
    openUrlPolicy: {
      requireUserInteraction: true,
      whitelist: [],
    },
  },
});

// Promote to DotLottieWorker only after measuring at least three simultaneous
// animations or a complex asset against the configured worker threshold.

if (reduceMotion) {
  void player.setFrame(0);
}

const observer = new IntersectionObserver(([entry]) => {
  if (entry.isIntersecting) player.unfreeze();
  else player.freeze();
});
observer.observe(canvas);
