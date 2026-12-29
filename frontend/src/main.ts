import { createApp } from 'vue'
import { createPinia } from 'pinia'

import App from './App.vue'
import router from './router'
//导入element-plus组件
import ElementPlus from 'element-plus'
//导入element-plus的css文件
import 'element-plus/dist/index.css'
//ElementPlus的国际化配置
import zhCn from 'element-plus/es/locale/lang/zh-cn'
//需要对所有的icon图标进行全局注册
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
//引入全局CSS清除默认样式
import '@/assets/css/global.css'

const app = createApp(App)
const pinia = createPinia()

//启用pinia
app.use(pinia)
//安装路由
app.use(router)
//注册 Element Plus 所有组件，并把语言环境设为中文
app.use(ElementPlus, {
  locale: zhCn
})

//对ElementPlus的所有图标进行全局注册
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

// 把应用挂载到 index.html 里的
app.mount('#app')
