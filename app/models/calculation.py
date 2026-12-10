# app/models/calculation.py
"""
Calculation Models Module

This module defines the database models for calculations using SQLAlchemy ORM.
It demonstrates several advanced patterns:

1. Polymorphic inheritance - One table for all calculation types
2. Factory pattern - Using create() to instantiate the right calculation subclass
3. Strategy pattern - Each calculation type implements its own business logic
4. Single Responsibility Principle - Each calculation type does one thing

These models are designed for a calculator application that supports
basic mathematical operations (addition, subtraction, multiplication, division)
and two advanced ones (power and modulus).
"""

from datetime import datetime
import uuid
from functools import reduce
from typing import List
from sqlalchemy import Column, String, DateTime, ForeignKey, JSON, Float
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, declared_attr
from sqlalchemy.ext.declarative import declared_attr
from app.database import Base
from app.operations import add, subtract, multiply, divide, power, modulus

class AbstractCalculation:
    """
    Abstract base class for calculations.
    
    This class defines the common schema and behavior for all calculation types.
    It uses SQLAlchemy's @declared_attr to dynamically declare attributes
    that will be part of the concrete model class.
    
    Design Pattern: Template Method - Defines the skeleton of the calculation
    algorithm in a method, deferring some steps to subclasses.
    """
    
    @declared_attr
    def __tablename__(cls):
        """
        Defines the table name for all calculation types.
        
        Using a single table for all calculation types (single table inheritance).
        """
        return 'calculations'

    @declared_attr
    def id(cls):
        """
        Primary key for the calculation.
        
        Using UUID instead of auto-incrementing integer:
        - Provides global uniqueness
        - Hides record count
        - Allows for distributed systems
        - Improves security (not guessable)
        """
        return Column(
            UUID(as_uuid=True), 
            primary_key=True, 
            default=uuid.uuid4,  # Auto-generate UUIDs
            nullable=False
        )

    @declared_attr
    def user_id(cls):
        """
        Foreign key to the user who owns this calculation.
        
        The 'ondelete=CASCADE' means if a user is deleted, all their
        calculations will also be deleted (referential integrity).
        """
        return Column(
            UUID(as_uuid=True), 
            ForeignKey('users.id', ondelete='CASCADE'),
            nullable=False,
            index=True  # Index for faster queries filtering by user_id
        )

    @declared_attr
    def type(cls):
        """
        Type of calculation, used for polymorphic identity.
        
        This column identifies which calculation subclass to use
        when loading records from the database.
        """
        return Column(
            String(50), 
            nullable=False,
            index=True  # Index for faster queries filtering by type
        )

    @declared_attr
    def inputs(cls):
        """
        JSON column storing the input values for the calculation.
        
        Using JSON type allows flexible storage of any number of inputs.
        """
        return Column(
            JSON, 
            nullable=False
        )

    @declared_attr
    def result(cls):
        """
        The calculated result value.
        
        This can be NULL when a calculation is first created
        and before the result is computed.
        """
        return Column(
            Float,
            nullable=True
        )

    @declared_attr
    def created_at(cls):
        """
        Timestamp when the calculation was created.
        
        Automatically set to the current time when inserted.
        """
        return Column(
            DateTime, 
            default=datetime.utcnow,
            nullable=False
        )

    @declared_attr
    def updated_at(cls):
        """
        Timestamp when the calculation was last updated.
        
        Automatically updated to the current time when the record changes.
        """
        return Column(
            DateTime, 
            default=datetime.utcnow,
            onupdate=datetime.utcnow,
            nullable=False
        )

    @declared_attr
    def user(cls):
        """
        Relationship to the User model.
        
        This creates a bidirectional relationship with the User model,
        allowing easy navigation between related objects.
        """
        return relationship("User", back_populates="calculations")

    @classmethod
    def create(cls, calculation_type: str, user_id: uuid.UUID, inputs: List[float]) -> "Calculation":
        """
        Factory method to create calculation instances of the appropriate type.
        
        This implements the Factory Method design pattern, which provides an
        interface for creating objects but allows subclasses to decide which
        class to instantiate.
        
        Args:
            calculation_type: The type of calculation to create (e.g., "addition")
            user_id: The UUID of the user who owns this calculation
            inputs: List of numeric inputs for the calculation
            
        Returns:
            An instance of the appropriate Calculation subclass
            
        Raises:
            ValueError: If the calculation_type is not supported
        """
        calculation_class = CALCULATION_TYPES.get(calculation_type.lower())
        if not calculation_class:
            raise ValueError(f"Unsupported calculation type: {calculation_type}")
        return calculation_class(user_id=user_id, inputs=inputs)

    def get_result(self) -> float:
        """
        Validate the inputs, then compute the result.

        Template Method: the checks every calculation needs live here once;
        subclasses only say *which operation* to apply (see `operation` below).

        Raises:
            ValueError: If inputs are not a list or have fewer than 2 numbers
            NotImplementedError: If a subclass defines no operation
        """
        if not isinstance(self.inputs, list):
            raise ValueError("Inputs must be a list of numbers.")
        if len(self.inputs) < 2:
            raise ValueError("Inputs must be a list with at least two numbers.")
        if self.operation is None:
            raise NotImplementedError
        # Apply the operation left to right: [a, b, c] -> operation(operation(a, b), c)
        return reduce(self.operation, self.inputs)

    # The two-number function a subclass applies (from app.operations).
    # staticmethod() stops Python from passing `self` to it.
    operation = None

    def __repr__(self):
        """
        String representation of the calculation for debugging.
        
        Returns:
            str: A string showing the calculation type and inputs
        """
        return f"<Calculation(type={self.type}, inputs={self.inputs})>"

class Calculation(Base, AbstractCalculation):
    """
    Base calculation model that inherits from SQLAlchemy Base and AbstractCalculation.
    
    This class enables SQLAlchemy's polymorphic inheritance by:
    1. Specifying which column to use for type discrimination (polymorphic_on)
    2. Defining the identity value for the base class (polymorphic_identity)
    
    The concrete calculation subclasses (Addition, Subtraction, Power, etc.) will
    inherit from this class and specify their own polymorphic identities.
    """
    __mapper_args__ = {
        "polymorphic_on": "type",
        "polymorphic_identity": "calculation",
        #"with_polymorphic": "*"  # Eager load all subclass columns (commented out)
    }

class Addition(Calculation):
    """
    Addition: [1, 2, 3] -> 1 + 2 + 3 = 6
    """
    __mapper_args__ = {"polymorphic_identity": "addition"}
    operation = staticmethod(add)


class Subtraction(Calculation):
    """
    Sequential subtraction: [10, 3, 2] -> 10 - 3 - 2 = 5
    """
    __mapper_args__ = {"polymorphic_identity": "subtraction"}
    operation = staticmethod(subtract)


class Multiplication(Calculation):
    """
    Multiplication: [2, 3, 4] -> 2 * 3 * 4 = 24
    """
    __mapper_args__ = {"polymorphic_identity": "multiplication"}
    operation = staticmethod(multiply)


class Division(Calculation):
    """
    Sequential division: [10, 2, 5] -> 10 / 2 / 5 = 1
    Division by zero raises ValueError (checked in operations.divide).
    """
    __mapper_args__ = {"polymorphic_identity": "division"}
    operation = staticmethod(divide)


class Power(Calculation):
    """
    Exponentiation, left to right: 
    Examples:
    [2, 3]    -> 2 ^ 3 = 8
    [2, 3, 2] -> (2 ^ 3) ^ 2 = 64
    Edge cases (zero base, huge or fractional exponents) live in operations.power.
    """
    __mapper_args__ = {"polymorphic_identity": "power"}
    operation = staticmethod(power)


class Modulus(Calculation):
    """
    Remainder, left to right:     
    Examples:
        [10, 3]    -> 10 % 3 = 1
        [17, 5, 3] -> (17 % 5) % 3 = 2
    """
    __mapper_args__ = {"polymorphic_identity": "modulus"}
    operation = staticmethod(modulus)


# Lists the supported types in one place for easy validation and factory creation.
CALCULATION_TYPES = {
    "addition": Addition,
    "subtraction": Subtraction,
    "multiplication": Multiplication,
    "division": Division,
    "power": Power,
    "modulus": Modulus,
}