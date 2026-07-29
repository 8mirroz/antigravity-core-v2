'use client';

import { DotLottieReact } from '@lottiefiles/dotlottie-react';
import { useEffect, useRef, useState } from 'react';

export function HeroMotion() {
  const [reduced, setReduced] = useState(true);
  const containerRef = useRef<HTMLDivElement | null>(null);
  const observerRef = useRef<IntersectionObserver | null>(null);

  useEffect(() => {
    const query = window.matchMedia('(prefers-reduced-motion: reduce)');
    const update = () => setReduced(query.matches);
    update();
    query.addEventListener('change', update);
    return () => query.removeEventListener('change', update);
  }, []);

  useEffect(() => () => observerRef.current?.disconnect(), []);

  return (
    <div ref={containerRef}>
      <DotLottieReact
        src="/assets/lottie/hero.lottie"
        autoplay={!reduced}
        loop={!reduced}
        aria-hidden="true"
        stateMachineConfig={{
          openUrlPolicy: {
            requireUserInteraction: true,
            whitelist: [],
          },
        }}
        dotLottieRefCallback={(player) => {
          observerRef.current?.disconnect();
          if (!player || !containerRef.current) return;
          observerRef.current = new IntersectionObserver(([entry]) => {
            if (entry.isIntersecting) player.unfreeze();
            else player.freeze();
          });
          observerRef.current.observe(containerRef.current);
        }}
      />
    </div>
  );
}
