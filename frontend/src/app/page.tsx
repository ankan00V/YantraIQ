// Copyright (c) 2026 Ankan Ghosh
// All rights reserved.

'use client';

import { useEffect, useRef } from 'react';
import { ChevronDown } from 'lucide-react';
import Link from 'next/link';

export default function Home() {
  const videoRef = useRef<HTMLVideoElement>(null);

  useEffect(() => {
    const video = videoRef.current;
    if (!video) return;

    let fadeOutStarted = false;
    const FADE_DURATION = 500; // 0.5s in ms

    const handleTimeUpdate = () => {
      const timeLeft = video.duration - video.currentTime;
      
      // Start fade out 0.5s before end
      if (timeLeft <= FADE_DURATION / 1000 && !fadeOutStarted) {
        fadeOutStarted = true;
        const startOpacity = parseFloat(video.style.opacity || '1');
        const startTime = performance.now();

        const fadeOut = (currentTime: number) => {
          const elapsed = currentTime - startTime;
          const progress = Math.min(elapsed / FADE_DURATION, 1);
          video.style.opacity = String(startOpacity * (1 - progress));

          if (progress < 1) {
            requestAnimationFrame(fadeOut);
          }
        };

        requestAnimationFrame(fadeOut);
      }
    };

    const handleEnded = () => {
      video.style.opacity = '0';
      fadeOutStarted = false;
      
      setTimeout(() => {
        video.currentTime = 0;
        
        // Fade in
        const startTime = performance.now();
        const fadeIn = (currentTime: number) => {
          const elapsed = currentTime - startTime;
          const progress = Math.min(elapsed / FADE_DURATION, 1);
          video.style.opacity = String(progress);

          if (progress < 1) {
            requestAnimationFrame(fadeIn);
          }
        };

        video.play();
        requestAnimationFrame(fadeIn);
      }, 100);
    };

    // Initial fade in
    video.style.opacity = '0';
    const startTime = performance.now();
    const initialFadeIn = (currentTime: number) => {
      const elapsed = currentTime - startTime;
      const progress = Math.min(elapsed / FADE_DURATION, 1);
      video.style.opacity = String(progress);

      if (progress < 1) {
        requestAnimationFrame(initialFadeIn);
      }
    };
    
    video.play();
    requestAnimationFrame(initialFadeIn);

    video.addEventListener('timeupdate', handleTimeUpdate);
    video.addEventListener('ended', handleEnded);

    return () => {
      video.removeEventListener('timeupdate', handleTimeUpdate);
      video.removeEventListener('ended', handleEnded);
    };
  }, []);

  return (
    <div className="relative min-h-screen overflow-hidden">
      {/* Background Video */}
      <video
        ref={videoRef}
        className="absolute inset-0 w-full h-full object-cover"
        muted
        playsInline
        preload="auto"
      >
        <source
          src="https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20260328_065045_c44942da-53c6-4804-b734-f9e07fc22e08.mp4"
          type="video/mp4"
        />
      </video>

      {/* Content */}
      <div className="relative z-10 min-h-screen flex flex-col overflow-visible">
        {/* Navbar */}
        <nav className="w-full py-5 px-8">
          <div className="flex items-center justify-between">
            {/* Logo */}
            <div className="inline-flex items-center gap-1">
              <span className="font-devanagari font-semibold text-xl text-foreground">
                यंत्र
              </span>
              <span
                className="font-general font-semibold text-xl bg-clip-text text-transparent"
                style={{
                  backgroundImage: 'linear-gradient(to left, #6366f1, #a855f7, #fcd34d)',
                }}
              >
                IQ
              </span>
            </div>

            {/* Nav Items */}
            <div className="flex items-center gap-8">
              <button className="flex items-center gap-1 text-foreground/90 hover:text-foreground transition-colors">
                Platform
                <ChevronDown className="w-4 h-4" />
              </button>
              <button className="text-foreground/90 hover:text-foreground transition-colors">
                Solutions
              </button>
              <button className="text-foreground/90 hover:text-foreground transition-colors">
                Pricing
              </button>
              <button className="flex items-center gap-1 text-foreground/90 hover:text-foreground transition-colors">
                Resources
                <ChevronDown className="w-4 h-4" />
              </button>
            </div>

            {/* CTA */}
            <Link href="/login" className="liquid-glass rounded-full px-4 py-2 text-foreground font-medium hover:bg-white/5 transition-colors">
              Get Started
            </Link>
          </div>

          {/* Divider */}
          <div
            className="h-[1px] mt-[3px] w-full"
            style={{
              backgroundImage: 'linear-gradient(to right, transparent, rgba(255,255,255,0.2), transparent)',
            }}
          />
        </nav>

        {/* Hero Content */}
        <div className="flex-1 flex items-center justify-center relative">
          {/* Blurred overlay shape */}
          <div
            className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[984px] h-[527px] opacity-90 bg-gray-950 blur-[82px] pointer-events-none"
          />

          <div className="relative z-10 text-center">
            <h1 className="font-general font-normal leading-[1.02] tracking-[-0.024em]" style={{ fontSize: '220px' }}>
              <span className="text-foreground">Yantra</span>
              <span
                className="bg-clip-text text-transparent"
                style={{
                  backgroundImage: 'linear-gradient(to left, #6366f1, #a855f7, #fcd34d)',
                }}
              >
                IQ
              </span>
            </h1>

            <p className="text-hero-sub text-lg leading-8 max-w-md mx-auto mt-[9px] opacity-80">
              The predictive layer for every asset<br />your enterprise depends on
            </p>

            <Link href="/login" className="liquid-glass inline-block rounded-full px-[29px] py-[24px] mt-[25px] text-foreground font-semibold hover:bg-white/5 transition-colors">
              Book a Demo
            </Link>
          </div>
        </div>

        {/* Logo Marquee */}
        <div className="pb-10">
          <div className="max-w-5xl mx-auto flex items-center gap-12">
            <p className="text-foreground/50 text-sm whitespace-nowrap">
              Trusted by teams<br />managing critical assets
            </p>

            <div className="flex-1 overflow-hidden">
              <div className="flex gap-16 animate-marquee">
                {/* First set */}
                {['Ferrum', 'Anvil', 'Meridian', 'Ironbridge', 'Cortex', 'Halden'].map((name) => (
                  <div key={name} className="flex items-center gap-3 whitespace-nowrap">
                    <div className="liquid-glass w-6 h-6 rounded-lg flex items-center justify-center text-xs font-semibold text-foreground">
                      {name[0]}
                    </div>
                    <span className="text-base font-semibold text-foreground">{name}</span>
                  </div>
                ))}
                {/* Duplicate for seamless loop */}
                {['Ferrum', 'Anvil', 'Meridian', 'Ironbridge', 'Cortex', 'Halden'].map((name, i) => (
                  <div key={`${name}-${i}`} className="flex items-center gap-3 whitespace-nowrap">
                    <div className="liquid-glass w-6 h-6 rounded-lg flex items-center justify-center text-xs font-semibold text-foreground">
                      {name[0]}
                    </div>
                    <span className="text-base font-semibold text-foreground">{name}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

