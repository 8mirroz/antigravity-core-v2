import type { NextConfig } from 'next';

const nextConfig: NextConfig = {
  // ============================================
  // PRODUCTION OPTIMIZATIONS
  // ============================================
  poweredByHeader: false,
  compress: true,
  generateEtags: true,
  reactStrictMode: true,

  // Output configuration for Docker
  output: 'standalone',

  // ============================================
  // IMAGE OPTIMIZATION
  // ============================================
  images: {
    formats: ['image/avif', 'image/webp'],
    deviceSizes: [640, 750, 828, 1080, 1200, 1920, 2048, 3840],
    imageSizes: [16, 32, 48, 64, 96, 128, 256, 384],
    minimumCacheTTL: 60,
    dangerouslyAllowSVG: false,
    contentDispositionType: 'attachment',
    contentSecurityPolicy: "default-src 'self'; script-src 'none'; sandbox;",
    remotePatterns: [
      {
        protocol: 'https',
        hostname: '**.your-cdn.com',
        port: '',
        pathname: '/**',
      },
    ],
  },

  // ============================================
  // SECURITY HEADERS
  // ============================================
  async headers() {
    return [
      {
        source: '/:path*',
        headers: [
          {
            key: 'X-DNS-Prefetch-Control',
            value: 'on',
          },
          {
            key: 'Strict-Transport-Security',
            value: 'max-age=63072000; includeSubDomains; preload',
          },
          {
            key: 'X-XSS-Protection',
            value: '1; mode=block',
          },
          {
            key: 'X-Frame-Options',
            value: 'SAMEORIGIN',
          },
          {
            key: 'X-Content-Type-Options',
            value: 'nosniff',
          },
          {
            key: 'Referrer-Policy',
            value: 'strict-origin-when-cross-origin',
          },
          {
            key: 'Permissions-Policy',
            value: 'camera=(), microphone=(), geolocation=(), interest-cohort=()',
          },
        ],
      },
      {
        source: '/:path*/:file*.(ico|jpg|jpeg|png|gif|svg|webp|avif)',
        headers: [
          {
            key: 'Cache-Control',
            value: 'public, max-age=31536000, immutable',
          },
        ],
      },
      {
        source: '/:path*/:file*.(woff2)',
        headers: [
          {
            key: 'Cache-Control',
            value: 'public, max-age=31536000, immutable',
          },
        ],
      },
    ];
  },

  // ============================================
  // REDIRECTS
  // ============================================
  async redirects() {
    return [
      {
        source: '/home',
        destination: '/',
        permanent: true,
      },
    ];
  },

  // ============================================
  // REWRITES
  // ============================================
  async rewrites() {
    return [
      {
        source: '/blog/:path*',
        destination: 'https://your-blog.com/:path*',
      },
    ];
  },

  // ============================================
  // WEBPACK OPTIMIZATIONS
  // ============================================
  webpack: (config, { isServer, dev }) => {
    if (!isServer && !dev) {
      // Client-side code splitting
      config.optimization.splitChunks = {
        chunks: 'all',
        cacheGroups: {
          default: false,
          vendors: false,
          // Common code shared between pages
          commons: {
            name: 'commons',
            chunks: 'all',
            minChunks: 2,
          },
          // Framework code (React, etc.)
          framework: {
            name: 'framework',
            chunks: 'all',
            test: /[\\/]node_modules[\\/](react|react-dom|scheduler)[\\/]/,
            priority: 40,
          },
          // UI library code
          ui: {
            name: 'ui',
            chunks: 'all',
            test: /[\\/]node_modules[\\/](@your-org\/ui|@radix-ui)[\\/]/,
            priority: 30,
          },
          // Utility libraries
          lib: {
            name: 'lib',
            chunks: 'all',
            test: /[\\/]node_modules[\\/](lodash-es|date-fns|zod)[\\/]/,
            priority: 20,
          },
        },
      };
    }

    return config;
  },

  // ============================================
  // EXPERIMENTAL FEATURES
  // ============================================
  experimental: {
    // Optimize package imports (tree-shaking)
    optimizePackageImports: [
      '@your-org/ui',
      'lodash-es',
      'recharts',
      'lucide-react',
      'date-fns',
      'zod',
    ],
    // Cache components for hybrid rendering
    cacheComponents: true,
    // Enable React Compiler (if available)
    // reactCompiler: true,
    // Instrumentation hook
    instrumentationHook: true,
  },

  // ============================================
  // LOGGING
  // ============================================
  logging: {
    fetches: {
      fullUrl: true,
    },
  },
};

export default nextConfig;
