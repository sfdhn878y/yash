<template>
  <div class="login">
    <h2>Login</h2>

    <form @submit.prevent="loginUser">
      <input v-model="form.email" placeholder="Email" required />
      <input v-model="form.password" type="password" placeholder="Password" required />

      <button type="submit">Login</button>
    </form>

    <p style="color:green" v-if="successMsg">{{ successMsg }}</p>
    <p style="color:red" v-if="errorMsg">{{ errorMsg }}</p>
  </div>
</template>

<script>
import axios from "axios"

export default {
  name: "Login",

  data() {
    return {
      form: {
        email: "",
        password: ""
      },
      successMsg: "",
      errorMsg: ""
    }
  },

  methods: {
    loginUser() {
      axios.post("http://127.0.0.1:5000/login", this.form)
        .then(res => {
          this.successMsg = res.data.msg
          this.errorMsg = ""

          // ✅ Save JWT token
          localStorage.setItem("token", res.data.token)

          // ✅ Save user role
          localStorage.setItem("role", res.data.user.role)

          // ✅ Redirect based on role
          const role = res.data.user.role

          if (role === "admin") {
            this.$router.push("/admin")
          } else if (role === "company") {
            this.$router.push("/company")
          } else {
            this.$router.push("/student")
          }
        })
        .catch(err => {
          this.errorMsg = err.response?.data?.msg || "Login failed"
          this.successMsg = ""
        })
    }
  }
}
</script>

<style>
.login {
  width: 300px;
  margin: auto;
}
input {
  display: block;
  margin: 10px 0;
  padding: 8px;
  width: 100%;
}
button {
  padding: 10px;
  width: 100%;
}
</style>