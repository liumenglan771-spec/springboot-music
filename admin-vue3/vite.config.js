import path from 'path'
import { fileURLToPath } from 'url'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

const rootDir = fileURLToPath(new URL('.', import.meta.url))
const appSrc = path.resolve(rootDir, 'src')
const adminDist = path.resolve(rootDir, '../springbooton398-backend-v4/src/main/resources/static/app')

export default defineConfig({
  base: './',
  plugins: [vue()],
  resolve: {
    extensions: ['.mjs', '.js', '.mts', '.ts', '.jsx', '.tsx', '.json', '.vue'],
    alias: [
      {
        find: /^element-plus$/,
        replacement: path.resolve(rootDir, 'node_modules/element-plus/lib/index.js')
      },
      {
        find: '@',
        replacement: appSrc
      }
    ]
  },
  css: {
    preprocessorOptions: {
      scss: {
        silenceDeprecations: ['legacy-js-api']
      }
    }
  },
  server: {
    host: '0.0.0.0',
    port: 8081,
    strictPort: true,
    proxy: {
      '/springbooton398': {
        target: 'http://localhost:8088',
        changeOrigin: true,
        rewrite: (p) => p
      }
    }
  },
  build: {
    outDir: adminDist,
    emptyOutDir: true,
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (!id.includes('node_modules')) {
            return null
          }
          if (id.includes('node_modules/echarts')) {
            return 'vendor-echarts'
          }
          if (id.includes('node_modules/element-plus')) {
            return 'vendor-element-plus'
          }
          if (id.includes('node_modules/axios') || id.includes('node_modules/js-md5')) {
            return 'vendor-utils'
          }
          return null
        }
      }
    }
  }
})
