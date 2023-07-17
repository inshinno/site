/* eslint-disable no-undef */
/* eslint-disable @typescript-eslint/no-var-requires */

const CopyPlugin = require('copy-webpack-plugin')
const CssMinimizerPlugin = require('css-minimizer-webpack-plugin')
const HtmlWebpackPlugin = require('html-webpack-plugin')
const MiniCssExtractPlugin = require('mini-css-extract-plugin')
const RemoveEmptyScriptsPlugin = require('webpack-remove-empty-scripts')
const TerserPlugin = require('terser-webpack-plugin')
// const { SubresourceIntegrityPlugin } = require('webpack-subresource-integrity')

const { resolve } = require('node:path')


const config = (_env, argv) => {
  const devMode = argv.mode === 'development'

  return ({
    entry: {
      cc: [
        './v2/cc/cc.ts',
        './v2/cc/cc.scss',
      ],
      article_list: [
        './v2/index_type/s/article-list.scss',
      ],
      article: [
        './v2/index_type/s/article.ts',
        './v2/index_type/s/article.scss',
        './v2/calcture/all.scss',
      ],
      about: [
        './v2/index_type/s/article.ts',
        './v2/index_type/s/about.scss',
        './v2/calcture/all.scss',
      ],
      album: [
        './v2/index_type/s/album.scss',
      ],
      files: [
        './v2/index_type/c/files.ts',
        './v2/index_type/c/files.scss',
      ],
      messages: [
        './v2/index_type/m/msgboard.scss',
        './v2/index_type/m/msgboard.ts'
      ],
      err: [
        './v2/index_type/etc/noindex/err.css'
      ]
    },
    output: {
      path: resolve(__dirname, '../../assets/dist'),
      publicPath: '/dist/',
      clean: true,
      crossOriginLoading: 'anonymous',
      ...(devMode ? {
        filename: '[name].bundle.js',
        chunkFilename: '[name].js',
        assetModuleFilename: '[name][ext][query]',
        pathinfo: false,
      } : {
        filename: 'v2/[contenthash]/[name].bundle.js',
        chunkFilename: 'v2/[contenthash]/[name].js',
        assetModuleFilename: 'v2/[contenthash]/[name][ext][query]',
        pathinfo: true,
      })
    },
    plugins: [
      new HtmlWebpackPlugin({
        chunks: ['cc'],
        template: '../template/html/cc.jinja',
        filename: '../../serve/html/cc.jinja',
        scriptLoading: 'blocking',
        inject: false
      }),
      new CopyPlugin({
        patterns: [{
          from: '../template/html/layer.jinja',
          to: '../../serve/html/layer.jinja'
        }],
      }),
      new HtmlWebpackPlugin({
        chunks: ['article_list'],
        template: '../template/html/s/listview.jinja',
        filename: '../../serve/html/s/listview.jinja',
        inject: false
      }),
      new HtmlWebpackPlugin({
        chunks: ['article'],
        template: '../template/html/s/article.jinja',
        filename: '../../serve/html/s/article.jinja',
        inject: false
      }),
      new HtmlWebpackPlugin({
        chunks: ['about'],
        template: '../template/html/s/layerindex.jinja',
        filename: '../../serve/html/s/layerindex.jinja',
        inject: false
      }),
      new HtmlWebpackPlugin({
        chunks: ['album'],
        template: '../template/html/s/album.jinja',
        filename: '../../serve/html/s/album.jinja',
        inject: false
      }),
      new HtmlWebpackPlugin({
        chunks: ['files'],
        template: '../template/html/c/fileview.jinja',
        filename: '../../serve/html/c/fileview.jinja',
        inject: false
      }),
      new HtmlWebpackPlugin({
        chunks: ['messages'],
        template: '../template/html/m/msgboard.jinja',
        filename: '../../serve/html/m/msgboard.jinja',
        inject: false
      }),
      new CopyPlugin({
        patterns: [
          {
            from: '../template/html/c/doc/retro.jinja',
            to: '../../serve/html/c/doc/retro.jinja'
          },
          {
            from: '../template/html/c/doc/mdretro.jinja',
            to: '../../serve/html/c/doc/mdretro.jinja'
          }
        ],
      }),
      new HtmlWebpackPlugin({
        chunks: ['err'],
        template: '../template/html/etc/noindex/err.jinja',
        filename: '../../serve/html/etc/noindex/err.jinja',
        inject: false
      }),

      ...(devMode ? [] : [
        // new SubresourceIntegrityPlugin(),
        new MiniCssExtractPlugin({
          filename: (
            devMode ? '[name].css' : 'v2/[contenthash]/[name].css'
          ),
          ignoreOrder: false,
        }),
        new RemoveEmptyScriptsPlugin()
      ])
    ],
    module: {
      rules: [
        {
          test: /\.(sa|sc|c)ss$/,
          use: [
            devMode ? 'style-loader' : MiniCssExtractPlugin.loader,
            'css-loader',
            {
              loader: 'postcss-loader',
              options: {
                postcssOptions: {
                  plugins: [
                    [
                      'autoprefixer'
                    ],
                  ],
                },
              },
            },
            'sass-loader',
          ],
        },
        {
          test: /\.ts$/,
          use: 'ts-loader',
          exclude: /node_modules/,
        },
      ]
    },
    resolve: {
      extensions: ['.ts', '.js']
    },
    optimization: (devMode ? {
    } : {
      splitChunks: {
        chunks: 'all'
      },
      minimizer: [
        new CssMinimizerPlugin({
          minify: CssMinimizerPlugin.cssoMinify
        }),
        new TerserPlugin()
      ],
      removeEmptyChunks: true
    }),
    devtool: devMode ? 'eval' : 'nosources-source-map',
    watchOptions: {
      poll: true,
      ignored: /node_modules/
    }
  })
}

exports.default = config