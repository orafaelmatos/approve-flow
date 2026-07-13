/** @type {import('next').NextConfig} */
const nextConfig = {
  output: "standalone",
  transpilePackages: ["@procureflow/shared"],
  eslint: {
    ignoreDuringBuilds: true,
  },
};

export default nextConfig;
