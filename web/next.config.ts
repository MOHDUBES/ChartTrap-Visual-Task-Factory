import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "export",
  images: {
    unoptimized: true,
  },
  webpack: (config, { dev }) => {
    if (dev) {
      // Avoid OneDrive locking .next/cache/webpack/*.pack.gz in dev mode.
      config.cache = { type: "memory" };
    }
    return config;
  },
};

export default nextConfig;
