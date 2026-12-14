# Master Concept - Statement of Work (SOW) Template v2026

**Partner Name:** Master Concept International Ltd  
**Customer Name:** [Insert Full Customer Name]  
**Project Name:** [Insert Project Name]  
**Date:** [YYYY-MM-DD]  
**Lead:** Master Concept Delivery Team ([Project Owner, e.g., Amy Lu])  

---

## Contents

- [Executive Summary](#executive-summary)
- [Project Overview](#project-overview)
- [Project Objectives](#project-objectives)
- [1. Company Profile](#1-company-profile)
  - [1.1 Partner Overview](#11-partner-overview)
  - [1.2 Customer Overview](#12-customer-overview)
- [2. Requirements and Solution Overview](#2-requirements-and-solution-overview)
  - [2.1 Functional Requirements](#21-functional-requirements)
  - [2.2 Non-Functional Requirements](#22-non-functional-requirements)
  - [2.3 Architecture Overview](#23-architecture-overview)
  - [2.4 Google Cloud Consumption Plan](#24-google-cloud-consumption-plan)
- [3. Activities](#3-activities)
  - [3.1 Phase 1 : Discovery & Design](#31-phase-1--discovery--design)
  - [3.2 Phase 2 : Implementation & Migration](#32-phase-2--implementation--migration)
  - [3.3 Phase 3 : Testing & Performance Tuning](#33-phase-3--testing--performance-tuning)
  - [3.4 Phase 4 : Launch & Operations Hand-over](#34-phase-4--launch--operations-hand-over)
- [4. Deliverables](#4-deliverables)
- [5. Out-of-Scope, Assumptions, and Risks](#5-out-of-scope-assumptions-and-risks)
  - [5.1 Out of Scope](#51-out-of-scope)
  - [5.2 Assumptions](#52-assumptions)
  - [5.3 Risks](#53-risks)
- [6. SOW Success Criteria](#6-sow-success-criteria)
- [7. Estimated Timeline](#7-estimated-timeline)
- [8. Project Roles](#8-project-roles)
- [9. Costs](#9-costs)
  - [9.1 Professional Services Costs](#91-professional-services-costs)
  - [9.2 Expenses](#92-expenses)
- [10. Acceptance](#10-acceptance)

---

## Executive Summary

This Statement of Work (SOW) outlines the scope, activities, deliverables, and estimated timelines for [Project Name] provided to [Customer Name]. This project aims to address [Customer's core pain points] and achieve [core business value] through [briefly describe technical means, e.g., Generative AI or Google Cloud Infrastructure].

This scope of work will be funded with Google Partner Services Funds (PSF) (as applicable).


## Project Overview

This project consists of the following high-level activities:
- [Activity 1]
- [Activity 2]
- [Activity 3]


## Project Objectives

- [Objective 1]
- [Objective 2]
- [Objective 3]


## 1. Company Profile


### 1.1 Partner Overview

Master Concept, founded in 2003, is a leading Google Cloud Partner in the Asia-Pacific region. With profound technical expertise and industry experience, we specialize in providing end-to-end solutions for Google Cloud Platform (GCP) and Generative AI, dedicated to helping enterprises achieve digital transformation.


### 1.2 Customer Overview

[Provide a brief introduction to the Customer, their industry standing, and their current state of usage regarding Google Cloud or related technical solutions.]


## 2. Requirements and Solution Overview


### 2.1 Functional Requirements

| # | Functional Requirement | Associated GCP Component |
| :--- | :--- | :--- |
| 1 | [e.g., Multi-Role Agent Orchestration] | Cloud Run, Pub/Sub |
| 2 | [e.g., Smart FAQ Bypass Routing] | Agent Platform Vector Search, Gemini 3.5 Flash |


### 2.2 Non-Functional Requirements

| # | Non-Functional Requirement |
| :--- | :--- |
| 1 | [Ultra-Low Latency (Performance): API response latency kept under 250ms] |
| 2 | [Data Security & Compliance (Security): Cloud Armor and IAP configuration] |


### 2.3 Architecture Overview

[Insert Architecture Diagram Here]

| Architecture Element | Component Name | Attributes & Positioning | Core API & Key Integration Points |
| :--- | :--- | :--- | :--- |
| External / Source System | Customer Touchpoints | Client Channels | Input Source |
| Security & Orchestration | Cloud Armor & Run | GCP Serverless Computing | Gateway & Controller |
| AI Inference & Search | Agent Platform | Google Cloud Services | Gemini 3.1 Pro / 3.5 Flash |
| Data & Analytics Layer | Cloud SQL & BigQuery | GCP Data Services | Analytics & Storage |


### 2.4 Google Cloud Consumption Plan

Months 1-3: Estimated monthly consumption remains around $[X] - $[Y] USD ([brief driver, e.g. including incremental usage for parallel system testing and debugging]).


Months 4-12: [Brief driver, e.g. As new markets go live and production workloads scale], future monthly consumption is expected to smoothly grow to $[A] - $[B] USD.


## 3. Activities

This project is organized into the following phases:


### 3.1 Phase 1 : Discovery & Design

- Task 1: [Requirement Workshops]
- Task 2: [Technical Design Documentation]


### 3.2 Phase 2 : Implementation & Migration

- Task 1: [Core Module Deployment]
- Task 2: [Pipeline & Component Integration]


### 3.3 Phase 3 : Testing & Performance Tuning

- Task 1: [End-to-End Dialogue / Integration Testing]
- Task 2: [High-Concurrency Load Testing]


### 3.4 Phase 4 : Launch & Operations Hand-over

- Task 1: [Production Go-Live Execution]
- Task 2: [Operations Handoff & UAT Sign-off]


## 4. Deliverables

Deliverables for this engagement include:

| Phase | Deliverable | Description | Deliverable format |
| :--- | :--- | :--- | :--- |
| Phase 1: Design | Technical Design Document (TDD) | Logical architecture diagram and spec | PDF / Doc |
| Phase 2: Development | Core Codebase Package | Containerized codebase and deployment scripts | Git Repo / Zip |
| Phase 3: Testing | Performance & Load Analysis Report | Latency metrics and load test data | PDF |
| Phase 4: Handover | Operations Hand-over Manual | Maintenance guide and signed UAT forms | PDF |


## 5. Out-of-Scope, Assumptions, and Risks


### 5.1 Out of Scope

- [Out of scope item 1]
- [Out of scope item 2]


### 5.2 Assumptions

- Customer will provide required data and permissions in a timely manner.


### 5.3 Risks

| Risk | Mitigation Strategy |
| :--- | :--- |
| [Risk Item 1] | [Mitigation Strategy 1] |


## 6. SOW Success Criteria

The success of this project is determined by the fulfillment of the following criteria, confirmed in writing by the Customer:

- **Deliverable Completion:** 100% completion and delivery of all documents, code, and configurations specified in Section 4.
- **Standardized Landing Zone Deployment:** 100% deployment of resource isolation, IAM least privilege, and billing alerts under the new Billing Account.
- **SLA & Performance Metrics:** Agent Platform calling Gemini 3.5 Flash achieves TTFT < 1.5 seconds; BigQuery time-series SQL execution < 5 seconds; production environment achieves 99.9% availability SLA.
- **Zero-Downtime Cutover:** Successful production cutover with zero data loss and business downtime < 30 minutes.
- **Proof of Execution & Acceptance Gate:** The customer must provide formal written sign-off for each deliverable defined in Section 4. Formal sign-off on all deliverables is a mandatory prerequisite for validating successful Proof of Execution (POE) and triggering Google PSF funding release.


## 7. Estimated Timeline

SOW Start Date (estimated): [YYYY-MM-DD]  
SOW End Date (estimated): [YYYY-MM-DD]  

| Phase | Week | Activities |
| :--- | :--- | :--- |
| Phase 1: Discovery & Design | Week 1 | Kick-off & Design Spec |
| Phase 2: Implementation | Weeks 2-6 | Core Development |
| Phase 3: Testing & Acceptance | Weeks 7-8 | Testing & Load Stress |
| Phase 4: Go-live & Handover | Week 9 | Production Deployment & Handover |


## 8. Project Roles

Partner will provide the following resources for this engagement:

| Name | Partner role | Responsibilities | Location |
| :--- | :--- | :--- | :--- |
| James Zhang | Engagement Manager | Project Management | Hangzhou China |
| Eddie Shao | Solution Architect | Technical Lead | Hangzhou China |
| Amy Lu | AI / Data Engineer | Implementation | Hangzhou China |
| Yankel Yang | QA / Tester | Testing | Hangzhou China |

| Name | Readiness Portal ID |
| :--- | :--- |
| James Zhang | MASJZRNW4 |
| Eddie Shao | MASJSIAE5 |
| Amy Lu | MASALUGD3 |
| Yankel Yang | MASYYLCH9 |

Customer Roles:

| Customer role | Responsibilities |
| :--- | :--- |
| Customer Product Owner | Business direction & Sign-off |
| Technical Architect | Technical coordination & Access |


## 9. Costs


### 9.1 Professional Services Costs

| Services | Cost |
| :--- | :--- |
| Fixed Price for Professional Services | $XX,XXX USD |
| Included taxes | Yes |
| Total Cost | $XX,XXX USD |
| Google PSF Funding | $XX,XXX USD |
| Net cost to Customer | $0 USD |


### 9.2 Expenses

All expenses, if agreed to between Customer and Partner, shall be paid by Customer.


## 10. Acceptance

**Customer Name**

Name:  
Title:  
Signature: ……………………………………………………  
Date:  

**Master Concept International Ltd**

Name: Jason Liang  
Title: General Manager  
Signature: ……………………………………………………  
Date:  
