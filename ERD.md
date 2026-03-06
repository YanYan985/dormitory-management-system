# Entity-Relationship Diagram (ERD)

The following Mermaid diagram represents the data structure of the Dormitory Management System.

```mermaid
erDiagram
    USER ||--o| STUDENT : "has profile"
    USER ||--o{ NOTIFICATION : "receives"
    STUDENT ||--o{ REGISTRATION : "submits"
    ROOM ||--o{ REGISTRATION : "assigned to"
    STUDENT ||--o{ PAYMENT : "makes"
    
    USER {
        string username
        string email
        string password
        string role
        datetime created_at
    }
    
    STUDENT {
        string student_code PK
        string name
        string gender
        date birth_date
        string phone
        string address
        string avatar
    }
    
    ROOM {
        string room_number PK
        string building
        int capacity
        int current_occupancy
        decimal price
        string status
    }
    
    REGISTRATION {
        int id PK
        string status
        datetime registration_date
    }
    
    PAYMENT {
        int id PK
        decimal amount
        datetime payment_date
        string payment_method
        string status
    }
    
    NOTIFICATION {
        int id PK
        string title
        string message
        bool is_read
        datetime created_at
    }
```
