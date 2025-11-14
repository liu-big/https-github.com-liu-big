<template>
  <div id="app">
    <router-view />
  </div>
</template>

<script>
export default {
  name: 'App'
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', Arial, sans-serif;
  background-color: #f5f5f5;
}

#app {
  height: 100%;
}

table {
  width: 100%;
  border-collapse: collapse;
}

button {
  outline: none;
  cursor: pointer;
}

input, textarea {
  outline: none;
  border: 1px solid #ddd;
  padding: 8px;
  border-radius: 4px;
}

input:focus, textarea:focus {
  border-color: #409eff;
}
</style>