# generated from rosidl_generator_py/resource/_idl.py.em
# with input from morai_msgs:srv/ElevatorStatusSrv.idl
# generated code does not contain a copyright notice


# Import statements for member types

import builtins  # noqa: E402, I100

import rosidl_parser.definition  # noqa: E402, I100


class Metaclass_ElevatorStatusSrv_Request(type):
    """Metaclass of message 'ElevatorStatusSrv_Request'."""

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
                'morai_msgs.srv.ElevatorStatusSrv_Request')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__srv__elevator_status_srv__request
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__srv__elevator_status_srv__request
            cls._CONVERT_TO_PY = module.convert_to_py_msg__srv__elevator_status_srv__request
            cls._TYPE_SUPPORT = module.type_support_msg__srv__elevator_status_srv__request
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__srv__elevator_status_srv__request

            from std_msgs.msg import Empty
            if Empty.__class__._TYPE_SUPPORT is None:
                Empty.__class__.__import_type_support__()

    @classmethod
    def __prepare__(cls, name, bases, **kwargs):
        # list constant names here so that they appear in the help text of
        # the message class under "Data and other attributes defined here:"
        # as well as populate each message instance
        return {
        }


class ElevatorStatusSrv_Request(metaclass=Metaclass_ElevatorStatusSrv_Request):
    """Message class 'ElevatorStatusSrv_Request'."""

    __slots__ = [
        '_empty',
    ]

    _fields_and_field_types = {
        'empty': 'std_msgs/Empty',
    }

    SLOT_TYPES = (
        rosidl_parser.definition.NamespacedType(['std_msgs', 'msg'], 'Empty'),  # noqa: E501
    )

    def __init__(self, **kwargs):
        assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
            'Invalid arguments passed to constructor: %s' % \
            ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        from std_msgs.msg import Empty
        self.empty = kwargs.get('empty', Empty())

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
        if self.empty != other.empty:
            return False
        return True

    @classmethod
    def get_fields_and_field_types(cls):
        from copy import copy
        return copy(cls._fields_and_field_types)

    @builtins.property
    def empty(self):
        """Message field 'empty'."""
        return self._empty

    @empty.setter
    def empty(self, value):
        if __debug__:
            from std_msgs.msg import Empty
            assert \
                isinstance(value, Empty), \
                "The 'empty' field must be a sub message of type 'Empty'"
        self._empty = value


# Import statements for member types

# Member 'time_stamp'
# Member 'ev_id'
# Member 'door_status'
# Member 'source_floor'
# Member 'target_floor'
# Member 'ev_floor'
# Member 'ev_velocity'
import array  # noqa: E402, I100

# already imported above
# import builtins

import math  # noqa: E402, I100

# already imported above
# import rosidl_parser.definition


class Metaclass_ElevatorStatusSrv_Response(type):
    """Metaclass of message 'ElevatorStatusSrv_Response'."""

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
                'morai_msgs.srv.ElevatorStatusSrv_Response')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._CREATE_ROS_MESSAGE = module.create_ros_message_msg__srv__elevator_status_srv__response
            cls._CONVERT_FROM_PY = module.convert_from_py_msg__srv__elevator_status_srv__response
            cls._CONVERT_TO_PY = module.convert_to_py_msg__srv__elevator_status_srv__response
            cls._TYPE_SUPPORT = module.type_support_msg__srv__elevator_status_srv__response
            cls._DESTROY_ROS_MESSAGE = module.destroy_ros_message_msg__srv__elevator_status_srv__response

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


class ElevatorStatusSrv_Response(metaclass=Metaclass_ElevatorStatusSrv_Response):
    """Message class 'ElevatorStatusSrv_Response'."""

    __slots__ = [
        '_header',
        '_time_stamp',
        '_ev_id',
        '_door_status',
        '_source_floor',
        '_target_floor',
        '_ev_floor',
        '_ev_velocity',
    ]

    _fields_and_field_types = {
        'header': 'std_msgs/Header',
        'time_stamp': 'sequence<double>',
        'ev_id': 'sequence<int64>',
        'door_status': 'sequence<int64>',
        'source_floor': 'sequence<int64>',
        'target_floor': 'sequence<int64>',
        'ev_floor': 'sequence<int64>',
        'ev_velocity': 'sequence<double>',
    }

    SLOT_TYPES = (
        rosidl_parser.definition.NamespacedType(['std_msgs', 'msg'], 'Header'),  # noqa: E501
        rosidl_parser.definition.UnboundedSequence(rosidl_parser.definition.BasicType('double')),  # noqa: E501
        rosidl_parser.definition.UnboundedSequence(rosidl_parser.definition.BasicType('int64')),  # noqa: E501
        rosidl_parser.definition.UnboundedSequence(rosidl_parser.definition.BasicType('int64')),  # noqa: E501
        rosidl_parser.definition.UnboundedSequence(rosidl_parser.definition.BasicType('int64')),  # noqa: E501
        rosidl_parser.definition.UnboundedSequence(rosidl_parser.definition.BasicType('int64')),  # noqa: E501
        rosidl_parser.definition.UnboundedSequence(rosidl_parser.definition.BasicType('int64')),  # noqa: E501
        rosidl_parser.definition.UnboundedSequence(rosidl_parser.definition.BasicType('double')),  # noqa: E501
    )

    def __init__(self, **kwargs):
        assert all('_' + key in self.__slots__ for key in kwargs.keys()), \
            'Invalid arguments passed to constructor: %s' % \
            ', '.join(sorted(k for k in kwargs.keys() if '_' + k not in self.__slots__))
        from std_msgs.msg import Header
        self.header = kwargs.get('header', Header())
        self.time_stamp = array.array('d', kwargs.get('time_stamp', []))
        self.ev_id = array.array('q', kwargs.get('ev_id', []))
        self.door_status = array.array('q', kwargs.get('door_status', []))
        self.source_floor = array.array('q', kwargs.get('source_floor', []))
        self.target_floor = array.array('q', kwargs.get('target_floor', []))
        self.ev_floor = array.array('q', kwargs.get('ev_floor', []))
        self.ev_velocity = array.array('d', kwargs.get('ev_velocity', []))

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
        if self.time_stamp != other.time_stamp:
            return False
        if self.ev_id != other.ev_id:
            return False
        if self.door_status != other.door_status:
            return False
        if self.source_floor != other.source_floor:
            return False
        if self.target_floor != other.target_floor:
            return False
        if self.ev_floor != other.ev_floor:
            return False
        if self.ev_velocity != other.ev_velocity:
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
    def time_stamp(self):
        """Message field 'time_stamp'."""
        return self._time_stamp

    @time_stamp.setter
    def time_stamp(self, value):
        if isinstance(value, array.array):
            assert value.typecode == 'd', \
                "The 'time_stamp' array.array() must have the type code of 'd'"
            self._time_stamp = value
            return
        if __debug__:
            from collections.abc import Sequence
            from collections.abc import Set
            from collections import UserList
            from collections import UserString
            assert \
                ((isinstance(value, Sequence) or
                  isinstance(value, Set) or
                  isinstance(value, UserList)) and
                 not isinstance(value, str) and
                 not isinstance(value, UserString) and
                 all(isinstance(v, float) for v in value) and
                 all(not (val < -1.7976931348623157e+308 or val > 1.7976931348623157e+308) or math.isinf(val) for val in value)), \
                "The 'time_stamp' field must be a set or sequence and each value of type 'float' and each double in [-179769313486231570814527423731704356798070567525844996598917476803157260780028538760589558632766878171540458953514382464234321326889464182768467546703537516986049910576551282076245490090389328944075868508455133942304583236903222948165808559332123348274797826204144723168738177180919299881250404026184124858368.000000, 179769313486231570814527423731704356798070567525844996598917476803157260780028538760589558632766878171540458953514382464234321326889464182768467546703537516986049910576551282076245490090389328944075868508455133942304583236903222948165808559332123348274797826204144723168738177180919299881250404026184124858368.000000]"
        self._time_stamp = array.array('d', value)

    @builtins.property
    def ev_id(self):
        """Message field 'ev_id'."""
        return self._ev_id

    @ev_id.setter
    def ev_id(self, value):
        if isinstance(value, array.array):
            assert value.typecode == 'q', \
                "The 'ev_id' array.array() must have the type code of 'q'"
            self._ev_id = value
            return
        if __debug__:
            from collections.abc import Sequence
            from collections.abc import Set
            from collections import UserList
            from collections import UserString
            assert \
                ((isinstance(value, Sequence) or
                  isinstance(value, Set) or
                  isinstance(value, UserList)) and
                 not isinstance(value, str) and
                 not isinstance(value, UserString) and
                 all(isinstance(v, int) for v in value) and
                 all(val >= -9223372036854775808 and val < 9223372036854775808 for val in value)), \
                "The 'ev_id' field must be a set or sequence and each value of type 'int' and each integer in [-9223372036854775808, 9223372036854775807]"
        self._ev_id = array.array('q', value)

    @builtins.property
    def door_status(self):
        """Message field 'door_status'."""
        return self._door_status

    @door_status.setter
    def door_status(self, value):
        if isinstance(value, array.array):
            assert value.typecode == 'q', \
                "The 'door_status' array.array() must have the type code of 'q'"
            self._door_status = value
            return
        if __debug__:
            from collections.abc import Sequence
            from collections.abc import Set
            from collections import UserList
            from collections import UserString
            assert \
                ((isinstance(value, Sequence) or
                  isinstance(value, Set) or
                  isinstance(value, UserList)) and
                 not isinstance(value, str) and
                 not isinstance(value, UserString) and
                 all(isinstance(v, int) for v in value) and
                 all(val >= -9223372036854775808 and val < 9223372036854775808 for val in value)), \
                "The 'door_status' field must be a set or sequence and each value of type 'int' and each integer in [-9223372036854775808, 9223372036854775807]"
        self._door_status = array.array('q', value)

    @builtins.property
    def source_floor(self):
        """Message field 'source_floor'."""
        return self._source_floor

    @source_floor.setter
    def source_floor(self, value):
        if isinstance(value, array.array):
            assert value.typecode == 'q', \
                "The 'source_floor' array.array() must have the type code of 'q'"
            self._source_floor = value
            return
        if __debug__:
            from collections.abc import Sequence
            from collections.abc import Set
            from collections import UserList
            from collections import UserString
            assert \
                ((isinstance(value, Sequence) or
                  isinstance(value, Set) or
                  isinstance(value, UserList)) and
                 not isinstance(value, str) and
                 not isinstance(value, UserString) and
                 all(isinstance(v, int) for v in value) and
                 all(val >= -9223372036854775808 and val < 9223372036854775808 for val in value)), \
                "The 'source_floor' field must be a set or sequence and each value of type 'int' and each integer in [-9223372036854775808, 9223372036854775807]"
        self._source_floor = array.array('q', value)

    @builtins.property
    def target_floor(self):
        """Message field 'target_floor'."""
        return self._target_floor

    @target_floor.setter
    def target_floor(self, value):
        if isinstance(value, array.array):
            assert value.typecode == 'q', \
                "The 'target_floor' array.array() must have the type code of 'q'"
            self._target_floor = value
            return
        if __debug__:
            from collections.abc import Sequence
            from collections.abc import Set
            from collections import UserList
            from collections import UserString
            assert \
                ((isinstance(value, Sequence) or
                  isinstance(value, Set) or
                  isinstance(value, UserList)) and
                 not isinstance(value, str) and
                 not isinstance(value, UserString) and
                 all(isinstance(v, int) for v in value) and
                 all(val >= -9223372036854775808 and val < 9223372036854775808 for val in value)), \
                "The 'target_floor' field must be a set or sequence and each value of type 'int' and each integer in [-9223372036854775808, 9223372036854775807]"
        self._target_floor = array.array('q', value)

    @builtins.property
    def ev_floor(self):
        """Message field 'ev_floor'."""
        return self._ev_floor

    @ev_floor.setter
    def ev_floor(self, value):
        if isinstance(value, array.array):
            assert value.typecode == 'q', \
                "The 'ev_floor' array.array() must have the type code of 'q'"
            self._ev_floor = value
            return
        if __debug__:
            from collections.abc import Sequence
            from collections.abc import Set
            from collections import UserList
            from collections import UserString
            assert \
                ((isinstance(value, Sequence) or
                  isinstance(value, Set) or
                  isinstance(value, UserList)) and
                 not isinstance(value, str) and
                 not isinstance(value, UserString) and
                 all(isinstance(v, int) for v in value) and
                 all(val >= -9223372036854775808 and val < 9223372036854775808 for val in value)), \
                "The 'ev_floor' field must be a set or sequence and each value of type 'int' and each integer in [-9223372036854775808, 9223372036854775807]"
        self._ev_floor = array.array('q', value)

    @builtins.property
    def ev_velocity(self):
        """Message field 'ev_velocity'."""
        return self._ev_velocity

    @ev_velocity.setter
    def ev_velocity(self, value):
        if isinstance(value, array.array):
            assert value.typecode == 'd', \
                "The 'ev_velocity' array.array() must have the type code of 'd'"
            self._ev_velocity = value
            return
        if __debug__:
            from collections.abc import Sequence
            from collections.abc import Set
            from collections import UserList
            from collections import UserString
            assert \
                ((isinstance(value, Sequence) or
                  isinstance(value, Set) or
                  isinstance(value, UserList)) and
                 not isinstance(value, str) and
                 not isinstance(value, UserString) and
                 all(isinstance(v, float) for v in value) and
                 all(not (val < -1.7976931348623157e+308 or val > 1.7976931348623157e+308) or math.isinf(val) for val in value)), \
                "The 'ev_velocity' field must be a set or sequence and each value of type 'float' and each double in [-179769313486231570814527423731704356798070567525844996598917476803157260780028538760589558632766878171540458953514382464234321326889464182768467546703537516986049910576551282076245490090389328944075868508455133942304583236903222948165808559332123348274797826204144723168738177180919299881250404026184124858368.000000, 179769313486231570814527423731704356798070567525844996598917476803157260780028538760589558632766878171540458953514382464234321326889464182768467546703537516986049910576551282076245490090389328944075868508455133942304583236903222948165808559332123348274797826204144723168738177180919299881250404026184124858368.000000]"
        self._ev_velocity = array.array('d', value)


class Metaclass_ElevatorStatusSrv(type):
    """Metaclass of service 'ElevatorStatusSrv'."""

    _TYPE_SUPPORT = None

    @classmethod
    def __import_type_support__(cls):
        try:
            from rosidl_generator_py import import_type_support
            module = import_type_support('morai_msgs')
        except ImportError:
            import logging
            import traceback
            logger = logging.getLogger(
                'morai_msgs.srv.ElevatorStatusSrv')
            logger.debug(
                'Failed to import needed modules for type support:\n' +
                traceback.format_exc())
        else:
            cls._TYPE_SUPPORT = module.type_support_srv__srv__elevator_status_srv

            from morai_msgs.srv import _elevator_status_srv
            if _elevator_status_srv.Metaclass_ElevatorStatusSrv_Request._TYPE_SUPPORT is None:
                _elevator_status_srv.Metaclass_ElevatorStatusSrv_Request.__import_type_support__()
            if _elevator_status_srv.Metaclass_ElevatorStatusSrv_Response._TYPE_SUPPORT is None:
                _elevator_status_srv.Metaclass_ElevatorStatusSrv_Response.__import_type_support__()


class ElevatorStatusSrv(metaclass=Metaclass_ElevatorStatusSrv):
    from morai_msgs.srv._elevator_status_srv import ElevatorStatusSrv_Request as Request
    from morai_msgs.srv._elevator_status_srv import ElevatorStatusSrv_Response as Response

    def __init__(self):
        raise NotImplementedError('Service classes can not be instantiated')
