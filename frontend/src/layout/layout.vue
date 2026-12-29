<template>
  <div>
    <el-container style="min-height: 100vh">
      <el-header style="display: flex; border-bottom: 1px solid #eee; background-color: #fff">
        <div
          style="
            display: flex;
            align-items: center;
            font-size: 20px;
            margin-left: 30px;
            font-weight: bold;
            flex: 1;
          "
        >
          <img style="width: 50px" src="@/assets/imgs/logo.png" alt="" />
          <div style="margin-left: 5px">智能实验室预约系统</div>
        </div>
        <div style="display: flex; align-items: center; cursor: pointer">
          <el-dropdown @command="handleCommand">
            <!-- 触发区域：头像和用户名 -->
            <div style="display: flex; align-items: center">
              <img style="width: 40px; border-radius: 50%" :src="userInfo.avatar" alt="" />
              <div>{{ userInfo.username }}</div>
            </div>

            <!-- 下拉菜单 -->
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="goProfile">个人信息</el-dropdown-item>
                <el-dropdown-item command="updatePassword">修改密码</el-dropdown-item>
                <el-dropdown-item divided command="logOut">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      <el-container>
        <el-aside width="250px">
          <el-menu :default-active="$router.currentRoute.value.path" router style="height: 100%">
            <el-menu-item index="/home">
              <el-icon><iconMenu /></el-icon>
              <span>系统首页</span>
            </el-menu-item>
            <el-menu-item index="/lablist" v-if="userInfo.role == 'student' ? true : false">
              <el-icon><OfficeBuilding /></el-icon>
              <span>实验室列表</span>
            </el-menu-item>
            <el-menu-item index="/lab" v-if="userInfo.role == 'admin' ? true : false">
              <el-icon><House /></el-icon>
              <span>实验室管理</span>
            </el-menu-item>
            <el-menu-item index="/equi" v-if="userInfo.role == 'admin' ? true : false">
              <el-icon><Setting /></el-icon>
              <span>设备管理列表</span>
            </el-menu-item>
            <el-menu-item index="/my-reservation" v-if="userInfo.role == 'student'">
              <el-icon><Checked /></el-icon>
              <span>我的预约</span>
            </el-menu-item>
            <el-menu-item index="/ai-chat">
              <el-icon><ChatDotRound /></el-icon>
              <span>智能助手</span>
            </el-menu-item>
            <el-menu-item index="/audit-reservation" v-if="userInfo.role == 'admin' ? true : false">
              <el-icon><Management /></el-icon>
              <span>预约管理</span>
            </el-menu-item>
            <el-menu-item index="/user" v-if="userInfo.role == 'admin' ? true : false">
              <el-icon><User /></el-icon>
              <span>用户管理</span>
            </el-menu-item>
            <el-menu-item index="/profile">
              <el-icon><User /></el-icon>
              <span>个人信息</span>
            </el-menu-item>
          </el-menu>
        </el-aside>
        <el-main>
          <!-- 子路由都会在router-view中显示（路由入口） -->
          <routerView />
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { Menu as IconMenu, OfficeBuilding } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'
import { logOut } from '@/utils/auth'
import { useUser } from '@/utils/user'

//解构用户信息
const { userInfo } = useUser()
//获取路由器实例
let $router = useRouter()

//下拉菜单选项的函数
const handleCommand = (command: string | number | object) => {
  if (command == 'logOut') {
    //清空当前用户信息
    logOut()
    $router.push('/login')
    ElMessage.success('成功退出登录')
  } else if (command == 'goProfile') {
    $router.push('/profile')
  } else if (command == 'updatePassword') {
    $router.push('/password')
  }
}
</script>

<style scoped></style>
