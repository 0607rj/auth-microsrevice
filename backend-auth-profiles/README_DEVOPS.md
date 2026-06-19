# Easy DevOps & Codebase Guide (Interview Preparation)

Welcome! This guide is written in **simple, plain English** to help you understand exactly how this codebase works, what it does, and how it is deployed on AWS using DevOps tools. 

---

## 1. What is a "Microservice"? (In Simple Words)
Imagine a giant restaurant:
*   In the old days (Monolith), one single chef did everything: cooked food, cleaned tables, served customers, and handled the cash register. If that one chef got sick, the whole restaurant shut down.
*   In the modern way (**Microservices**), the work is split into different people: one person only cooks, one person only cleans, and one person only takes cash. 
*   **This codebase is ONE microservice.** Its only job is to handle **Users, Logins, and Profiles**. Other things (like playing videos or messaging) are handled by different microservices.

---

## 2. What Does This Code Actually Do?
This microservice does 3 main things:

1.  **Google & Facebook Logins:**
    When a user clicks "Log in with Google" on their phone:
    *   The app sends a token to this code.
    *   This code checks with Google to make sure the user is real.
    *   If they are new, it registers them in the database. If they already have an account, it logs them in.
2.  **Profiles and Followers:**
    *   It lets users update their bio, location, name, and expertise categories.
    *   It manages who follows whom (like Instagram). If a user gets more than 999 followers, it automatically gives them a "Verified" badge.
3.  **Recommendations:**
    *   It looks at what you are interested in and suggests active creators you should follow.

### Key Files Made Simple:
*   [main.py](file:///C:/Users/happy/OneDrive/Desktop/fastapi/backend-auth-profiles/main.py): The **Start Button**. You run it to launch the server.
*   [apis/views.py](file:///C:/Users/happy/OneDrive/Desktop/fastapi/backend-auth-profiles/apis/views.py): The **Front Desk**. It receives requests from the internet (like "Log me in" or "Update my bio") and sends back responses.
*   [apis/social_login.py](file:///C:/Users/happy/OneDrive/Desktop/fastapi/backend-auth-profiles/apis/social_login.py): The **Security Guard**. It double-checks with Google and Facebook to verify user logins.
*   [utils/db.py](file:///C:/Users/happy/OneDrive/Desktop/fastapi/backend-auth-profiles/utils/db.py): The **Filing Cabinet Connection**. It connects the code to the MongoDB database where user profiles are stored.
*   [utils/security.py](file:///C:/Users/happy/OneDrive/Desktop/fastapi/backend-auth-profiles/utils/security.py): The **Key Maker**. It creates temporary secure passes called **JWT Tokens**. When you log in, you get an Access Token (lasts 1 day) so you don't have to enter your password on every click.

---

## 3. The DevOps Tools Explained (Simply)

When deploying to AWS, you will use these DevOps tools. Here is how to explain them to an interviewer:

### A. What is Docker?
*   **Simple Explanation:** Think of Docker as a **shipping container**. 
*   **Why we use it:** In the past, code worked on the developer's laptop but crashed on the server because of different Python versions. Docker packages the python code, the library dependencies, and the operating system settings together into a container. Wherever the container goes (your computer, AWS, or Azure), it runs exactly the same.

### B. What is Nginx?
*   **Simple Explanation:** Think of Nginx as the **receptionist/security guard at the office lobby gate**.
*   **Why we use it:** Users on the internet should not talk directly to your Python code (for security and speed). Public traffic goes to Nginx first. Nginx handles SSL (HTTPS encryption) and passes clean requests to the Python application.

### C. What is Kubernetes (K8s / EKS)?
*   **Simple Explanation:** Think of Kubernetes as the **Manager of the Cargo Ship**.
*   **Why we use it:** If you have thousands of users, one Docker container will get overloaded and crash. Kubernetes automatically starts 2, 5, or 10 copies of your Docker container. If one container crashes, Kubernetes automatically destroys it and starts a fresh one in one second. 
*   **AWS EKS** is just AWS's version of Kubernetes.

---

## 4. How They Work Together on AWS (The Story)

Here is a step-by-step story of how your microservice runs in production:

1.  **A User visits your app:** 
    They type `https://auth.joinmyworld.live/` on their phone.
2.  **DNS Routing (Route 53):** 
    AWS Route 53 (the internet phonebook) redirects the phone's request to an **AWS Application Load Balancer (ALB)**.
3.  **Security Check (AWS ACM):** 
    The Load Balancer checks the SSL certificate (provided by AWS Certificate Manager) to make sure the connection is secure (HTTPS).
4.  **Traffic Direction (Ingress/Nginx):** 
    The request enters your **EKS Kubernetes Cluster**. The ingress controller routes the request to your Python container.
5.  **Running the Code (Pods):** 
    Your Starlette Python application receives the request, queries **MongoDB** (to read user details) or **S3** (to load profile pictures), and sends the answer back to the user.

---

## 5. Cheat-Sheet: Answering Interview Questions

### Q1: "How do you handle security in this app?"
*   **Answer:** *"We use **JWT (JSON Web Tokens)** for session security. When a user logs in, we generate an access token and a refresh token. The refresh token is saved in MongoDB with a TTL (Time-To-Live) index so it automatically expires and gets deleted after 3 days. All endpoint communications are encrypted using HTTPS terminate on the AWS Load Balancer."*

### Q2: "How do you scale this application if traffic increases?"
*   **Answer:** *"Since the application is containerized with Docker, we deploy it on AWS EKS (Kubernetes). We configure a Horizontal Pod Autoscaler (HPA). If CPU usage goes above 70%, Kubernetes automatically spins up more container pods to handle the load."*

### Q3: "Where do you store static media like profile pictures?"
*   **Answer:** *"We do not store files inside the container because containers are temporary. Instead, when a user uploads a profile picture, we stream it directly to an **AWS S3 bucket** using the `boto3` library and save only the image URL in the MongoDB document."*
