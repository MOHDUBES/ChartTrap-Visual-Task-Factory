"use client";

import React, { useEffect, useMemo, useState } from "react";
import Image from "next/image";
import { AnimatePresence, motion, useScroll, useTransform } from "framer-motion";
import { useTheme } from "./ThemeProvider";
import { useHydratedReducedMotion } from "./MotionPrimitives";
import { deterministicParticle, ParticleField, ThemeMidOverlay } from "./LivingParticles";

export function LivingBackground() {
  const { theme, themeConfig } = useTheme();
  const reduced = useHydratedReducedMotion();
  const [paused, setPaused] = useState(false);
  const [isDesktop, setIsDesktop] = useState(false);
  const [mouseOffset, setMouseOffset] = useState({ x: 0, y: 0 });

  const { scrollYProgress } = useScroll();
  const farParallaxY = useTransform(scrollYProgress, [0, 1], [0, -32]);
  const midParallaxY = useTransform(scrollYProgress, [0, 1], [0, -68]);
  const fgParallaxY = useTransform(scrollYProgress, [0, 1], [0, -24]);

  useEffect(() => {
    const onVisibility = () => setPaused(document.hidden);
    document.addEventListener("visibilitychange", onVisibility);

    const checkDevice = () => {
      const fine = window.matchMedia("(pointer: fine)").matches;
      setIsDesktop(fine && window.innerWidth >= 768);
    };
    checkDevice();
    window.addEventListener("resize", checkDevice);

    return () => {
      document.removeEventListener("visibilitychange", onVisibility);
      window.removeEventListener("resize", checkDevice);
    };
  }, []);

  useEffect(() => {
    if (reduced || !isDesktop || paused) return;
    let rafId = 0;
    let targetX = 0;
    let targetY = 0;

    const onPointerMove = (e: PointerEvent) => {
      targetX = (e.clientX / window.innerWidth - 0.5) * 20;
      targetY = (e.clientY / window.innerHeight - 0.5) * 20;
      if (!rafId) {
        rafId = requestAnimationFrame(() => {
          setMouseOffset({ x: targetX, y: targetY });
          rafId = 0;
        });
      }
    };

    window.addEventListener("pointermove", onPointerMove, { passive: true });
    return () => {
      window.removeEventListener("pointermove", onPointerMove);
      if (rafId) cancelAnimationFrame(rafId);
    };
  }, [reduced, isDesktop, paused]);

  const particleCount = isDesktop
    ? themeConfig.particles.countDesktop
    : themeConfig.particles.countMobile;

  const particles = useMemo(
    () => Array.from({ length: particleCount }, (_, i) => deterministicParticle(i)),
    [particleCount]
  );

  const animateMotion = !reduced && !paused;

  return (
    <div
      aria-hidden="true"
      data-paused={paused ? "true" : "false"}
      className="pointer-events-none fixed inset-0 -z-10 overflow-hidden select-none"
    >
      <div
        className="absolute inset-0 transition-colors duration-500"
        style={{
          background:
            "radial-gradient(circle at 22% 20%, var(--mesh-1), transparent 55%), radial-gradient(circle at 80% 70%, var(--mesh-2), transparent 52%)",
        }}
      />

      <AnimatePresence mode="sync">
        <motion.div
          key={theme}
          initial={reduced ? { opacity: 1 } : { opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.5, ease: "easeInOut" }}
          className="absolute inset-0"
        >
          <motion.div
            style={
              reduced ? undefined : { y: farParallaxY, x: isDesktop ? mouseOffset.x * 0.25 : 0 }
            }
            className="absolute -inset-6"
          >
            <Image
              src={themeConfig.art.far}
              alt=""
              fill
              sizes="100vw"
              loading="lazy"
              className="object-cover"
            />
          </motion.div>

          <motion.div
            style={
              reduced ? undefined : { y: midParallaxY, x: isDesktop ? mouseOffset.x * 0.55 : 0 }
            }
            className="absolute -inset-8"
          >
            <Image
              src={themeConfig.art.mid}
              alt=""
              fill
              sizes="100vw"
              loading="lazy"
              className="object-cover"
            />
            <ThemeMidOverlay theme={theme} animateMotion={animateMotion} />
          </motion.div>

          <motion.div
            style={
              reduced ? undefined : { y: fgParallaxY, x: isDesktop ? mouseOffset.x * 0.85 : 0 }
            }
            className="absolute inset-x-0 bottom-0 h-[36vh] min-h-[220px]"
          >
            <Image
              src={themeConfig.art.silhouette}
              alt=""
              fill
              sizes="100vw"
              loading="lazy"
              className="object-cover object-bottom"
            />
          </motion.div>

          <ParticleField
            particles={particles}
            kind={themeConfig.particles.kind}
            color={themeConfig.particles.color}
            secondaryColor={themeConfig.particles.secondaryColor}
            animateMotion={animateMotion}
          />
        </motion.div>
      </AnimatePresence>

      <div
        className="absolute inset-0 transition-colors duration-500"
        style={{ backgroundColor: "var(--scrim)" }}
      />
    </div>
  );
}
