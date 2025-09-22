# **Savannah Informatics Back End Dev – Challenge**


## **Backend Technical Challenge**

### **Background**

Most of our API services are written in **Python** and **Go**:

* REST and GraphQL APIs written in Python/Django/Django REST Framework and Go
* Majority of our services are containerized and running on **Kubernetes**.
  Kubernetes deployments are orchestrated using **Helm charts**.
  We also employ **Ansible playbooks** for configuration management for deployment on Debian-derivative Linux servers.
* **PostgreSQL** is the database of choice; although we don’t shy away from using Oracle or SQL Server when a client’s requirements demand so.

The technical interview will be built around a coding assignment designed to screen for the following basic skills:

* Experience in developing REST and GraphQL APIs in Python/Go
* Experience with a configuration management tool (e.g., Chef, Puppet, Ansible)
* Experience working with an Infrastructure as Code tool (e.g., Terraform or Pulumi) is an advantage
* Experience working with containers and container orchestration tools (e.g., Kubernetes)
* Experience writing automated tests at all levels (unit, integration, acceptance)
* Experience with CI/CD (any platform)

We will be particularly interested in:

* Testing + coverage + CI/CD
* HTTP and APIs (REST)
* OAuth2
* Web security (XSS, etc.)
* Logic and flow of thought
* Setting up a database
* Version control

---

## **Screening Test**

1. Create a simple **Python or Go service**.
2. Design a simple **customers and orders database** (keep it simple).
3. Add a **REST or GraphQL API** to input/upload customers and orders:

   * Customers: simple details (name, code)
   * Orders: simple details (item, amount, time)
4. Implement **authentication and authorization via OpenID Connect**.
5. When an order is added, send the customer an **SMS alert** (you can use Africa’s Talking SMS gateway and sandbox).
6. Write **unit tests** (with coverage checking) and set up **CI + automated CD**. Deploy to any **PaaS/FaaS/IaaS** of your choice.
7. Write a **README** for the project and host it on your GitHub.

---

**Contacts:**
📞 +254 790 360 360
✉️ [info@savannahinformatics.com](mailto:info@savannahinformatics.com)
🌍 [www.savannahinformatics.com](http://www.savannahinformatics.com)

---