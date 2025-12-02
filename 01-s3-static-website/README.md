# 🌐 Hosting a Static Website on AWS — Problem, Solution, and Limitations

## 🟣 Problem Statement
You want to host a simple static website made with **HTML, CSS, and JavaScript**.  
Your goals are:

- Host it **cheaply**
- No servers (fully serverless)
- Easy to set up

---

## 🟢 Solution: Amazon S3 (Static Website Hosting)

Amazon S3 can serve HTML, CSS, and JS files directly — ideal for serverless static hosting.

![alt text](image.png)

### ✅ Benefits
- No servers required
- Very low cost
- Automatic scaling
- Easy file upload and management

### 🔧 Setup Steps
1. Create an S3 bucket  
2. Enable **Static Website Hosting**  
3. Upload your website files  
4. Make objects publicly accessible  
5. Access your website via the S3 website endpoint  


---

## 🔴 Problems With Using S3 Alone

### ❌ 1. No HTTPS Support  
S3 static website endpoints do **not** support HTTPS.  
All traffic is plain HTTP → not secure.

### ❌ 2. Not Global (Region Bound)
- Website is stored in a specific AWS region  
- Users far from that region see high latency  
- No global caching

### ❌ 3. High Latency for Distant Users
- Requests travel all the way to the bucket’s region  
- No edge caching for faster delivery  


## 🔵 Important S3 Features

### **1. Bucket Names**
- Must be **globally unique**

### **2. Versioning**
- Default state: *null* (not enabled)
- When enabled: keeps every version of an object

### **3. Large Uploads**
- MAX size for single PUT → **5 GB**
- Use **Multipart Upload** for >100 MB

### **4. Logging**
- S3 Server Access Logging
- Log to a **different bucket** (avoid recursive logging)

### **5. Transfer Acceleration**
- Speeds up uploads using CloudFront edge locations
