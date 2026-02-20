<template>
  <div class="register">
    <h2>Register</h2>
    <form  @submit.prevent="submitForm">
      <input v-model="form.name" placeholder="Name" required />
        <input v-model="form.email" type="email" placeholder="Email" required />
        <input v-model="form.password" type="password" placeholder="Password" required />
        
        <select v-model="form.role" required>
            <option value="" disabled>Select Role</option>
            <option value="student">Student</option>
            <option value="company">Company</option>
        </select>

        <button type="submit">Register</button>
        </form>

        <!-- Messages -->
        
        <p v-if="successMsg" style="color: green">{{ successMsg }}</p>
        <p v-if="errorMsg" style="color: red">{{ errorMsg }}</p>
    </div>
    </template>

    <script>
    import axios from "axios";

    export default {
    data() {
        return {
      form: {
        name: "",
        email: "",
        password: "",
        role: "",
      },
      successMsg: "",
      errorMsg: "",
    };
  },
  methods: {
    submitForm() {
      this.successMsg = "";
      this.errorMsg = "";

      axios
        .post("http://localhost:5000/register", this.form)
        .then((response) => {
          // Success
          this.successMsg = response.data.msg;
          this.errorMsg = "";

          // Clear the form
          this.form.name = "";
          this.form.email = "";
          this.form.password = "";
          this.form.role = "";
        })
        .catch((error) => {
          // Error
          if (error.response && error.response.data) {
            this.errorMsg = error.response.data.msg || "Registration failed";
          } else {
            this.errorMsg = "Server not reachable";
          }
          this.successMsg = "";
        });
    },
  },
};
</script>
