from ariadne import QueryType, MutationType, ObjectType, make_executable_schema
from database import db_session
from models import WorkOrder, Customer
from datetime import datetime

# GraphQL schema definition
type_defs = """
    type Customer {
        id: ID!
        firstName: String!
        lastName: String!
        address: String!
        email: String!
        phoneNumber: String!
    }
    
    type WorkOrder {
        id: ID!
        workOrderType: String!
        schedule: String!
        customer: Customer!
    }
    
    type Query {
        workOrder(id: ID!): WorkOrder
        allWorkOrders: [WorkOrder!]!
    }
    
    type Mutation {
        createWorkOrder(
            workOrderType: String!
            schedule: String!
            customerId: ID
            firstName: String
            lastName: String
            address: String
            email: String
            phoneNumber: String
        ): WorkOrder!
    }
"""

# Configure Type resolvers for mapping snake_case -> camelCase
work_order_type = ObjectType("WorkOrder")
customer_type = ObjectType("Customer")

@work_order_type.field("workOrderType")
def resolve_work_order_type(obj, info):
    return obj.work_order_type

@customer_type.field("firstName")
def resolve_first_name(obj, info):
    return obj.first_name

@customer_type.field("lastName")
def resolve_last_name(obj, info):
    return obj.last_name

@customer_type.field("phoneNumber")
def resolve_phone_number(obj, info):
    return obj.phone_number

# Configure Query resolvers
query = QueryType()

@query.field("workOrder")
def resolve_work_order(_, info, id):
    work_order = db_session.query(WorkOrder).filter_by(id=int(id)).first()
    if not work_order:
        return None
    return work_order

@query.field("allWorkOrders")
def resolve_all_work_orders(_, info):
    return db_session.query(WorkOrder).all()

# Configure Mutation resolvers
mutation = MutationType()

@mutation.field("createWorkOrder")
def resolve_create_work_order(_, info, workOrderType, schedule, customerId=None, 
                               firstName=None, lastName=None, address=None, 
                               email=None, phoneNumber=None):
    if workOrderType not in ['install', 'service_call']:
        raise Exception("Work order type must be 'install' or 'service_call'")

    if customerId:
        customer = db_session.query(Customer).filter_by(id=int(customerId)).first()
        if not customer:
            raise Exception(f"Customer with ID {customerId} not found")
    else:
        if not all([firstName, lastName, address, email, phoneNumber]):
            raise Exception("All fields are mandatory when creating a customer")
        
        customer = Customer(
            first_name=firstName,
            last_name=lastName,
            address=address,
            email=email,
            phone_number=phoneNumber
        )
        db_session.add(customer)
        db_session.flush()
    
    work_order = WorkOrder(
        work_order_type=workOrderType,
        schedule=schedule,
        customer_id=customer.id
    )
    
    db_session.add(work_order)
    db_session.commit()
    
    return work_order

# Create executable schema
schema = make_executable_schema(type_defs, query, mutation, work_order_type, customer_type)
