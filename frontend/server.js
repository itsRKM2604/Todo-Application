
const express = require("express");

const app = express();

const PORT = 3000;

// Flask Backend URL
const TODO_API_URL = process.env.TODO_API_URL || "http://localhost:5000";

// Middleware
app.use(express.urlencoded({ extended: true }));
app.use(express.json());

// EJS Configuration
app.set("view engine", "ejs");
app.set("views", "./views");

// Static files
app.use(express.static("public"));


// Display Todos
app.get("/", async (req, res) => {

    try {

        const response = await fetch(`${TODO_API_URL}/todos`);

        if (!response.ok) {
            throw new Error("Unable to fetch todos");
        }

        const todos = await response.json();

        res.render("index", {
            todos: todos,
            error: null
        });

    } catch (error) {

        console.error("Backend Error:", error.message);

        res.status(503).render("index", {
            todos: [],
            error: "Backend is unavailable. Please try again."
        });
    }
});


// Add Todo
app.post("/add", async (req, res) => {

    try {

        const todo = req.body.todo;

        await fetch(`${TODO_API_URL}/todos`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                todo: todo
            })
        });

        res.redirect("/");

    } catch (error) {

        console.error("Add Todo Error:", error.message);

        res.status(503).send("Unable to add Todo");
    }
});


// Complete Todo
app.post("/complete/:id", async (req, res) => {

    try {

        await fetch(
            `${TODO_API_URL}/todos/${req.params.id}/complete`,
            {
                method: "PATCH"
            }
        );

        res.redirect("/");

    } catch (error) {

        console.error("Complete Todo Error:", error.message);

        res.status(503).send("Unable to complete Todo");
    }
});


// Delete Todo
app.post("/delete/:id", async (req, res) => {

    try {

        await fetch(
            `${TODO_API_URL}/todos/${req.params.id}`,
            {
                method: "DELETE"
            }
        );

        res.redirect("/");

    } catch (error) {

        console.error("Delete Todo Error:", error.message);

        res.status(503).send("Unable to delete Todo");
    }
});


// Start Server
app.listen(PORT, "0.0.0.0", () => {

    console.log(`Frontend running on port ${PORT}`);

});
