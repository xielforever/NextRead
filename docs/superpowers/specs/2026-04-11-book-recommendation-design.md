# Book Recommendation System Design

## 1. 概述 (Overview)

本项目旨在开发一个基于用户行为的混合模式图书推荐系统。系统将收集用户的多维度互动行为（如浏览、收藏、评分、购买等），通过离线批处理计算，为用户生成个性化的图书推荐列表。

### 1.1 核心目标

*   提供高质量的图书推荐，主要依赖协同过滤算法，并结合基于内容的推荐以解决冷启动问题。
*   构建一个可扩展的架构，支持前端快速迭代和后端推荐策略的独立优化。
*   确保系统的响应速度，通过预计算和缓存机制，实现首页推荐的毫秒级响应。

## 2. 系统架构 (Architecture)

采用 **方案二：离线批处理 + 缓存计算** 架构。系统主要由以下三个核心模块组成：

1.  **Frontend (客户端应用)**
    *   **技术栈**：Vue.js (Vue 3 + Composition API)
    *   **职责**：用户界面展示（包括首页推荐流、图书详情、搜索等）；异步收集并上报用户行为数据（打点）。
2.  **Backend API (核心业务服务)**
    *   **技术栈**：Python (FastAPI), PostgreSQL, Redis
    *   **职责**：处理用户注册/登录、图书元数据管理、接收行为打点数据并持久化到数据库；从 Redis 缓存中读取推荐列表并返回给前端。
3.  **Offline Recommendation Engine (离线推荐引擎)**
    *   **技术栈**：Python (Pandas, Scikit-learn 等数据科学库)
    *   **职责**：作为定时任务（Cron Job）运行，定期（如每日凌晨）从 PostgreSQL 拉取行为数据，执行推荐算法（User-CF, Item-CF, Content-Based），计算结果并写入 Redis 缓存。

## 3. 数据模型 (Data Models)

数据存储在 PostgreSQL 中。核心表结构如下：

*   **`users` (用户表)**
    *   `id`: UUID (Primary Key)
    *   `username`: String
    *   `email`: String
    *   `password_hash`: String
    *   `created_at`: Timestamp
*   **`books` (图书表)**
    *   `id`: UUID (Primary Key)
    *   `title`: String
    *   `author`: String
    *   `isbn`: String
    *   `cover_image_url`: String
    *   `description`: Text
    *   `categories`: Array[String] (或关联分类表)
    *   `published_date`: Date
*   **`user_behaviors` (用户行为日志表 - 核心)**
    *   `id`: UUID (Primary Key)
    *   `user_id`: UUID (Foreign Key -> users.id)
    *   `book_id`: UUID (Foreign Key -> books.id)
    *   `action_type`: Enum ('view', 'favor', 'rate', 'buy', 'search_click')
    *   `action_weight`: Float (行为权重，例如 view=1.0, favor=3.0, rate=用户评分, buy=5.0)
    *   `created_at`: Timestamp

## 4. 推荐策略设计 (Recommendation Strategy)

系统采用混合推荐策略，最终的推荐列表是多种召回策略的融合结果。

### 4.1 召回通道 (Recall Channels)

1.  **基于用户的协同过滤 (User-CF)**：寻找相似用户，推荐相似用户喜欢的书。权重：高（偏向发现性）。
2.  **基于物品的协同过滤 (Item-CF)**：根据用户近期交互过的图书，推荐相似图书。权重：极高（偏向相关性）。
3.  **基于内容的推荐 (Content-Based)**：提取图书特征（标签、作者、分类），为喜欢某类特征的用户推荐同类新书。权重：中（主要用于解决新书冷启动）。
4.  **热门榜单兜底 (Popularity Baseline)**：全局近期高分/高点击图书。权重：低（主要用于新用户冷启动兜底）。

### 4.2 融合与排序 (Ensemble & Ranking)

离线引擎将从各个召回通道获取候选图书池，进行去重后，根据当前用户近期的兴趣特征向量进行加权打分，取 Top N（如 Top 50）写入 Redis。

Redis 键值设计：
*   Key: `reco:user:{user_id}`
*   Value: `[book_id_1, book_id_2, ..., book_id_N]` (按推荐权重排序的 List)

## 5. 接口设计草案 (API Endpoints Draft)

*   `POST /api/v1/auth/login`: 用户登录
*   `POST /api/v1/behaviors`: 上报用户行为 (接收 `book_id`, `action_type`)
*   `GET /api/v1/recommendations`: 获取当前登录用户的推荐列表 (内部先查 Redis，若无则返回兜底热门数据)
*   `GET /api/v1/books/{book_id}`: 获取图书详情

## 6. 错误处理与容灾 (Error Handling & Fallback)

*   **缓存失效/穿透**：当 Redis 挂掉或某个用户的推荐缓存过期/未生成时，API 层必须能无缝降级，回退到数据库查询全局热门图书列表。
*   **离线任务失败**：如果夜间的推荐计算任务失败，Redis 中的旧数据可以设置较长的过期时间（如 48 小时），保证前端始终有数据可展示，同时触发报警。
*   **行为打点高并发**：若用户行为非常频繁，可以考虑在 API 层引入轻量级内存队列或批量写入机制，避免对 PostgreSQL 造成瞬间高压。

## 7. 待定项与已知约束 (TBD & Constraints)

*   **初始数据来源**：系统初始的图书元数据和历史行为数据将导入开源的公开数据集（例如 GoodReads 10K Dataset 或 Book-Crossing Dataset），以解决系统的冷启动问题并用于推荐算法的初步训练与验证。
*   **前端展示**：首页推荐的具体布局样式（如瀑布流或横向货架式）留待前端开发阶段基于实际数据展示效果再做最终确认。