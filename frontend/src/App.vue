<template>
  <el-container class="app-container">
    <el-header class="app-header">
      <div class="header-content">
        <h1 class="logo">以图搜图</h1>
        <el-menu
          :default-active="$route.path"
          mode="horizontal"
          router
          class="nav-menu"
        >
          <el-menu-item index="/">查重搜索</el-menu-item>
          <el-menu-item index="/library">图片库</el-menu-item>
          <el-menu-item index="/dashboard">统计面板</el-menu-item>
        </el-menu>
      </div>
    </el-header>
    <el-main class="app-main">
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup>
</script>

<style scoped>
.app-container {
  min-height: 100vh;
}
.app-header {
  background: #fff;
  border-bottom: 1px solid #e4e7ed;
  padding: 0 20px;
}
.header-content {
  display: flex;
  align-items: center;
  height: 60px;
}
.logo {
  font-size: 20px;
  font-weight: 700;
  color: #409eff;
  margin-right: 40px;
  white-space: nowrap;
}
.nav-menu {
  border-bottom: none;
}
.app-main {
  padding: 20px;
  background: #f5f7fa;
}
</style>
