import pytest
import json
from app import app
from database import db_session, Base, engine
from models import Customer, WorkOrder

@pytest.fixture(scope='function')
def client():
    """Configure Flask test client"""
    app.config['TESTING'] = True
    Base.metadata.create_all(bind=engine)
    
    with app.test_client() as client:
        yield client
    
    db_session.remove()
    Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope='function')
def sample_customer():
    customer = Customer(
        first_name='Ion',
        last_name='Popescu',
        address='Str. Mihai Viteazu nr. 10, Timisoara',
        email='ion.popescu@example.com',
        phone_number='0740123456'
    )
    db_session.add(customer)
    db_session.commit()
    return customer

class TestWorkOrderQueries:
    def test_create_work_order_with_new_customer(self, client):
        """Test creating a work order with a new customer"""
        mutation = """
            mutation {
                createWorkOrder(
                    workOrderType: "install"
                    schedule: "Monday 10:00 - 12:00"
                    firstName: "Maria"
                    lastName: "Ionescu"
                    address: "Bd. Revolutiei nr. 5, Cluj-Napoca"
                    email: "maria.ionescu@example.com"
                    phoneNumber: "0745678901"
                ) {
                    id
                    workOrderType
                    schedule
                    customer {
                        id
                        firstName
                        lastName
                        email
                    }
                }
            }
        """
        
        response = client.post('/graphql',
                              data=json.dumps({'query': mutation}),
                              content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        assert 'data' in data
        assert 'createWorkOrder' in data['data']
        work_order = data['data']['createWorkOrder']
        
        assert work_order['workOrderType'] == 'install'
        assert work_order['schedule'] == 'Monday 10:00 - 12:00'
        assert work_order['customer']['firstName'] == 'Maria'
        assert work_order['customer']['lastName'] == 'Ionescu'
    
    def test_create_work_order_with_existing_customer(self, client, sample_customer):
        """Test creating a work order with an existing customer"""
        mutation = f"""
            mutation {{
                createWorkOrder(
                    workOrderType: "service_call"
                    schedule: "Tuesday 20:00 - 22:00"
                    customerId: "{sample_customer.id}"
                ) {{
                    id
                    workOrderType
                    schedule
                    customer {{
                        id
                        firstName
                        lastName
                    }}
                }}
            }}
        """
        
        response = client.post('/graphql',
                              data=json.dumps({'query': mutation}),
                              content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        work_order = data['data']['createWorkOrder']
        assert work_order['workOrderType'] == 'service_call'
        assert work_order['customer']['firstName'] == 'Ion'
    
    def test_get_work_order_by_id(self, client, sample_customer):
        """Test retrieving a work order by ID"""
        work_order = WorkOrder(
            work_order_type='install',
            schedule='Wednesday 9:00 - 11:00',
            customer_id=sample_customer.id
        )
        db_session.add(work_order)
        db_session.commit()
        
        query = f"""
            query {{
                workOrder(id: "{work_order.id}") {{
                    id
                    workOrderType
                    schedule
                    customer {{
                        firstName
                        lastName
                        address
                        email
                        phoneNumber
                    }}
                }}
            }}
        """
        
        response = client.post('/graphql',
                              data=json.dumps({'query': query}),
                              content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        result = data['data']['workOrder']
        assert result['id'] == str(work_order.id)
        assert result['workOrderType'] == 'install'
        assert result['customer']['firstName'] == 'Ion'
        assert result['customer']['email'] == 'ion.popescu@example.com'
    
    def test_get_all_work_orders(self, client, sample_customer):
        """Test retrieving all work orders"""
        work_order1 = WorkOrder(
            work_order_type='install',
            schedule='Thursday 10:00',
            customer_id=sample_customer.id
        )
        work_order2 = WorkOrder(
            work_order_type='service_call',
            schedule='Friday 20:00',
            customer_id=sample_customer.id
        )
        db_session.add_all([work_order1, work_order2])
        db_session.commit()
        
        query = """
            query {
                allWorkOrders {
                    id
                    workOrderType
                    schedule
                    customer {
                        firstName
                        lastName
                    }
                }
            }
        """
        
        response = client.post('/graphql',
                              data=json.dumps({'query': query}),
                              content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        work_orders = data['data']['allWorkOrders']
        assert len(work_orders) == 2
        assert work_orders[0]['workOrderType'] == 'install'
        assert work_orders[1]['workOrderType'] == 'service_call'
    
    def test_invalid_work_order_type(self, client):
        """Test validation for invalid work order type"""
        mutation = """
            mutation {
                createWorkOrder(
                    workOrderType: "invalid_type"
                    schedule: "Monday 10:00"
                    firstName: "Test"
                    lastName: "User"
                    address: "Test Address"
                    email: "test@example.com"
                    phoneNumber: "1234567890"
                ) {
                    id
                }
            }
        """
        
        response = client.post('/graphql',
                              data=json.dumps({'query': mutation}),
                              content_type='application/json')
        
        data = json.loads(response.data)
        assert 'errors' in data
        assert "must be 'install' or 'service_call'" in str(data['errors'])

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
