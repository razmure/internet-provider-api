# Internet Provider Work Order API

GraphQL API for managing work orders

## Setup
### 1. Create virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the app

```bash
python app.py
```

The application will run on `http://localhost:5000`

## API Usage

The API has a single endpoint: `POST /graphql`

### Available functionalities

#### 1. Create work order with new customer

```
mutation {
  createWorkOrder(
    workOrderType: "install"
    schedule: "Monday 11:00 - 14:00"
    firstName: "Test 1"
    lastName: "Test 1 last"
    address: "Arad, Arad"
    email: "razvan@test1.com"
    phoneNumber: "112345522"
  ) {
    id
    workOrderType
    schedule
    customer {
      id
      firstName
      lastName
      address
      email
      phoneNumber
        }
    }
}
```

#### 2. Create work order for existing customer

```
mutation {
  createWorkOrder(
    workOrderType: "service_call"
    schedule: "Tuesday 2:00 PM - 4:00 PM"
    customerId: "1"
  ) {
    id
    workOrderType
    schedule
    customer {
      id
      firstName
      lastName
    }
  }
}
```

#### 3. Get work order by ID

```
query {
  workOrder(id: "1") {
    id
    workOrderType
    schedule
    customer {
      firstName
      lastName
      address
      email
      phoneNumber
    }
  }
}
```

#### 4. Get all Work Orders

```graphql
query {
  allWorkOrders {
    id
    workOrderType
    schedule
    customer {
      id
      firstName
      lastName
      address
      email
      phoneNumber
    }
  }
}
```

## Running Tests

```bash
pytest test_app.py -v
```
