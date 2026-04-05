import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  experimental: {
    typedRoutes: false,
    useWasmBinary: true
  }
};

export default nextConfig;
