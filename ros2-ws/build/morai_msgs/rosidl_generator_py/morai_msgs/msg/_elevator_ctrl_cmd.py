# generated from rosidl_generator_py/resource/_idl.py.em
# with input from morai_msgs:msg/ElevatorCtrlCmd.idl
# generated code does not contain a copyright notice


# Import statements for member types

import builtins  # noqa: E402, I100

import math  # noqa: E402, I100

import rosidl_parser.definition  # noqa: E402, I100


class Metaclass_ElevatorCtrlCmd(type):
    """Metaclass of message 'ElevatorCtrlCmd'."""

    _CREATE_ROS_MESSAGE = None
    _CONVERT_FROM_PY = None
    _CONVERT_TO_PY = None
    _DESTROY_ROS_MESSAGE = None
    _TYPE_SUPPORT = None

    __constants = {
    }

    @classmethod
    def __import_type_support__(cls):
        try:
            from rosidl_generator_py import import_type_support
            module = import_type_support('morai_msgs')
        except ImportError:
            import logging
            import traceback
            logger = logging.getLogger(
                'morai_msgs.msg.ElevatorCtrlCmd')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__msg__elevator_ctrl_cmd
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__msg__elevator_ctrl_cmd
            cls._CONVERT_TO_PY = module.convert_to_py_msg__msg__elevator_ctrl_cmd
            cls._TYPE_SUPPORT = module.type_support_msg__msg__elevator_ctrl_cmd
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__msg__elevator_ctrl_cmd

            from std_msgs.msg import Header
            if Header.__class__._TYPE_SUPPORT is None:
                Header.__class__.__import_type_support__()

    @classmethod
    def __prepare__(cls, name, bases, **kwargs):
        # list constant names here so that they appear in the help text of
        # the message class under "Data and other attributes defined here:"
        # as well as populate each message instance
        return {
        }


class ElevatorCtrlCmd(metaclass=Metaclass_ElevatorCtrlCmd):
    """Message class 'ElevatorCtrlCmd'."""

    __slots__ = [
        '_header',
        '_ev_id',
        '_door_open_signal',
        '_door_close_signal',
        '_source_floor_control_signal',
        '_target_floor_control_signal',
        '_source_floor',
        '_target_floor',
        '_departure_acceleration',
        '_arrival_acceleration',
        '_target_velocity',
    ]

    _fields_and_field_types = {
        'header': 'std_msgs/Header',
        'ev_id': 'int64',
        'door_open_signal': 'boolean',
        'door_close_signal': 'boolean',
        'source_floor_control_signal': 'boolean',
        'target_floor_control_signal': 'boolean',
        'source_floor': 'int64',
        'target_floor': 'int64',
        'departure_acceleration': 'double',
        'arrival_acceleration': 'double',
        'target_velocity': 'double',
    }

    SLOT_TYPES = (
        rosidl_parser.definition.NamespacedType(['std_msgs', 'msg'], 'Header'),  # noqa: E501
        rosidl_parser.definition.BasicType('int64'),  # noqa: E501
        rosidl_parser.definition.BasicType('boolean'),  # noqa: E501
        rosidl_parser.definition.BasicType('boolean'),  # noqa: E501
        rosidl_parser.definition.BasicType('boolean'),  # noqa: E501
        rosidl_parser.definition.BasicType('boolean'),  # noqa: E501
        rosidl_parser.definition.BasicType('int64'),  # noqa: E501
        rosidl_parser.definition.BasicType('int64'),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
        rosidl_parser.definition.BasicType('double'),  # noqa: E501
    )

    def __init__(self, **kwargs):
        assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
            'Invalid arguments passed to constructor: %s' % \
            ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        from std_msgs.msg import Header
        self.header = kwargs.get('header', Header())
        self.ev_id = kwargs.get('ev_id', int())
        self.door_open_signal = kwargs.get('door_open_signal', bool())
        self.door_close_signal = kwargs.get('door_close_signal', bool())
        self.source_floor_control_signal = kwargs.get('source_floor_control_signal', bool())
        self.target_floor_control_signal = kwargs.get('target_floor_control_signal', bool())
        self.source_floor = kwargs.get('source_floor', int())
        self.target_floor = kwargs.get('target_floor', int())
        self.departure_acceleration = kwargs.get('departure_acceleration', float())
        self.arrival_acceleration = kwargs.get('arrival_acceleration', float())
        self.target_velocity = kwargs.get('target_velocity', float())

    def __repr__(self):
        typename = self.__class__.__module__.split('.')
        typename.pop()
        typename.append(self.__class__.__name__)
        args = []
        for s, t in zip(self.__slots__, self.SLOT_TYPES):
            field = getattr(self, s)
            fieldstr = repr(field)
            # We use Python array type for fields that can be directly stored
            # in them, and "normal" sequences for everything else.  If it is
            # a type that we store in an array, strip off the 'array' portion.
            if (
                isinstance(t, rosidl_parser.definition.AbstractSequence) and
                isinstance(t.value_type, rosidl_parser.definition.BasicType) and
                t.value_type.typename in ['float', 'double', 'int8', 'uint8', 'int16', 'uint16', 'int32', 'uint32', 'int64', 'uint64']
            ):
                if len(field) == 0:
                    fieldstr = '[]'
                else:
                    assert fieldstr.startswith('array(')
                    prefix = "array('X', "
                    suffix = ')'
                    fieldstr = fieldstr[len(prefix):-len(suffix)]
            args.append(s[1:] + '=' + fieldstr)
        return '%s(%s)' % ('.'.join(typename), ', '.join(args))

    def __eq__(self, other):
        if not isinstance(other, self.__class__):
            return False
        if self.header != other.header:
            return False
        if self.ev_id != other.ev_id:
            return False
        if self.door_open_signal != other.door_open_signal:
            return False
        if self.door_close_signal != other.door_close_signal:
            return False
        if self.source_floor_control_signal != other.source_floor_control_signal:
            return False
        if self.target_floor_control_signal != other.target_floor_control_signal:
            return False
        if self.source_floor != other.source_floor:
            return False
        if self.target_floor != other.target_floor:
            return False
        if self.departure_acceleration != other.departure_acceleration:
            return False
        if self.arrival_acceleration != other.arrival_acceleration:
            return False
        if self.target_velocity != other.target_velocity:
            return False
        return True

    @classmethod
    def get_fields_and_field_types(cls):
        from copy import copy
        return copy(cls._fields_and_field_types)

    @builtins.property
    def header(self):
        """Message field 'header'."""
        return self._header

    @header.setter
    def header(self, value):
        if __debug__:
            from std_msgs.msg import Header
            assert \
                isinstance(value, Header), \
                "The 'header' field must be a sub message of type 'Header'"
        self._header = value

    @builtins.property
    def ev_id(self):
        """Message field 'ev_id'."""
        return self._ev_id

    @ev_id.setter
    def ev_id(self, value):
        if __debug__:
            assert \
                isinstance(value, int), \
                "The 'ev_id' field must be of type 'int'"
            assert value >= -9223372036854775808 and value < 9223372036854775808, \
                "The 'ev_id' field must be an integer in [-9223372036854775808, 9223372036854775807]"
        self._ev_id = value

    @builtins.property
    def door_open_signal(self):
        """Message field 'door_open_signal'."""
        return self._door_open_signal

    @door_open_signal.setter
    def door_open_signal(self, value):
        if __debug__:
            assert \
                isinstance(value, bool), \
                "The 'door_open_signal' field must be of type 'bool'"
        self._door_open_signal = value

    @builtins.property
    def door_close_signal(self):
        """Message field 'door_close_signal'."""
        return self._door_close_signal

    @door_close_signal.setter
    def door_close_signal(self, value):
        if __debug__:
            assert \
                isinstance(value, bool), \
                "The 'door_close_signal' field must be of type 'bool'"
        self._door_close_signal = value

    @builtins.property
    def source_floor_control_signal(self):
        """Message field 'source_floor_control_signal'."""
        return self._source_floor_control_signal

    @source_floor_control_signal.setter
    def source_floor_control_signal(self, value):
        if __debug__:
            assert \
                isinstance(value, bool), \
                "The 'source_floor_control_signal' field must be of type 'bool'"
        self._source_floor_control_signal = value

    @builtins.property
    def target_floor_control_signal(self):
        """Message field 'target_floor_control_signal'."""
        return self._target_floor_control_signal

    @target_floor_control_signal.setter
    def target_floor_control_signal(self, value):
        if __debug__:
            assert \
                isinstance(value, bool), \
                "The 'target_floor_control_signal' field must be of type 'bool'"
        self._target_floor_control_signal = value

    @builtins.property
    def source_floor(self):
        """Message field 'source_floor'."""
        return self._source_floor

    @source_floor.setter
    def source_floor(self, value):
        if __debug__:
            assert \
                isinstance(value, int), \
                "The 'source_floor' field must be of type 'int'"
            assert value >= -9223372036854775808 and value < 9223372036854775808, \
                "The 'source_floor' field must be an integer in [-9223372036854775808, 9223372036854775807]"
        self._source_floor = value

    @builtins.property
    def target_floor(self):
        """Message field 'target_floor'."""
        return self._target_floor

    @target_floor.setter
    def target_floor(self, value):
        if __debug__:
            assert \
                isinstance(value, int), \
                "The 'target_floor' field must be of type 'int'"
            assert value >= -9223372036854775808 and value < 9223372036854775808, \
                "The 'target_floor' field must be an integer in [-9223372036854775808, 9223372036854775807]"
        self._target_floor = value

    @builtins.property
    def departure_acceleration(self):
        """Message field 'departure_acceleration'."""
        return self._departure_acceleration

    @departure_acceleration.setter
    def departure_acceleration(self, value):
        if __debug__:
            assert \
                isinstance(value, float), \
                "The 'departure_acceleration' field must be of type 'float'"
            assert not (value < -1.7976931348623157e+308 or value > 1.7976931348623157e+308) or math.isinf(value), \
                "The 'departure_acceleration' field must be a double in [-1.7976931348623157e+308, 1.7976931348623157e+308]"
        self._departure_acceleration = value

    @builtins.property
    def arrival_acceleration(self):
        """Message field 'arrival_acceleration'."""
        return self._arrival_acceleration

    @arrival_acceleration.setter
    def arrival_acceleration(self, value):
        if __debug__:
            assert \
                isinstance(value, float), \
                "The 'arrival_acceleration' field must be of type 'float'"
            assert not (value < -1.7976931348623157e+308 or value > 1.7976931348623157e+308) or math.isinf(value), \
                "The 'arrival_acceleration' field must be a double in [-1.7976931348623157e+308, 1.7976931348623157e+308]"
        self._arrival_acceleration = value

    @builtins.property
    def target_velocity(self):
        """Message field 'target_velocity'."""
        return self._target_velocity

    @target_velocity.setter
    def target_velocity(self, value):
        if __debug__:
            assert \
                isinstance(value, float), \
                "The 'target_velocity' field must be of type 'float'"
            assert not (value < -1.7976931348623157e+308 or value > 1.7976931348623157e+308) or math.isinf(value), \
                "The 'target_velocity' field must be a double in [-1.7976931348623157e+308, 1.7976931348623157e+308]"
        self._target_velocity = value
