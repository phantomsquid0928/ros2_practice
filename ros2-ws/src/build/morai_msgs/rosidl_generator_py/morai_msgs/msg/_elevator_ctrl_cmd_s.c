// generated from rosidl_generator_py/resource/_idl_support.c.em
// with input from morai_msgs:msg/ElevatorCtrlCmd.idl
// generated code does not contain a copyright notice
#define NPY_NO_DEPRECATED_API NPY_1_7_API_VERSION
#include <Python.h>
#include <stdbool.h>
#ifndef _WIN32
# pragma GCC diagnostic push
# pragma GCC diagnostic ignored "-Wunused-function"
#endif
#include "numpy/ndarrayobject.h"
#ifndef _WIN32
# pragma GCC diagnostic pop
#endif
#include "rosidl_runtime_c/visibility_control.h"
#include "morai_msgs/msg/detail/elevator_ctrl_cmd__struct.h"
#include "morai_msgs/msg/detail/elevator_ctrl_cmd__functions.h"

ROSIDL_GENERATOR_C_IMPORT
bool std_msgs__msg__header__convert_from_py(PyObject * _pymsg, void * _ros_message);
ROSIDL_GENERATOR_C_IMPORT
PyObject * std_msgs__msg__header__convert_to_py(void * raw_ros_message);

ROSIDL_GENERATOR_C_EXPORT
bool morai_msgs__msg__elevator_ctrl_cmd__convert_from_py(PyObject * _pymsg, void * _ros_message)
{
  // check that the passed message is of the expected Python class
  {
    char full_classname_dest[50];
    {
      char * class_name = NULL;
      char * module_name = NULL;
      {
        PyObject * class_attr = PyObject_GetAttrString(_pymsg, "__class__");
        if (class_attr) {
          PyObject * name_attr = PyObject_GetAttrString(class_attr, "__name__");
          if (name_attr) {
            class_name = (char *)PyUnicode_1BYTE_DATA(name_attr);
            Py_DECREF(name_attr);
          }
          PyObject * module_attr = PyObject_GetAttrString(class_attr, "__module__");
          if (module_attr) {
            module_name = (char *)PyUnicode_1BYTE_DATA(module_attr);
            Py_DECREF(module_attr);
          }
          Py_DECREF(class_attr);
        }
      }
      if (!class_name || !module_name) {
        return false;
      }
      snprintf(full_classname_dest, sizeof(full_classname_dest), "%s.%s", module_name, class_name);
    }
    assert(strncmp("morai_msgs.msg._elevator_ctrl_cmd.ElevatorCtrlCmd", full_classname_dest, 49) == 0);
  }
  morai_msgs__msg__ElevatorCtrlCmd * ros_message = _ros_message;
  {  // header
    PyObject * field = PyObject_GetAttrString(_pymsg, "header");
    if (!field) {
      return false;
    }
    if (!std_msgs__msg__header__convert_from_py(field, &ros_message->header)) {
      Py_DECREF(field);
      return false;
    }
    Py_DECREF(field);
  }
  {  // ev_id
    PyObject * field = PyObject_GetAttrString(_pymsg, "ev_id");
    if (!field) {
      return false;
    }
    assert(PyLong_Check(field));
    ros_message->ev_id = PyLong_AsLongLong(field);
    Py_DECREF(field);
  }
  {  // door_open_signal
    PyObject * field = PyObject_GetAttrString(_pymsg, "door_open_signal");
    if (!field) {
      return false;
    }
    assert(PyBool_Check(field));
    ros_message->door_open_signal = (Py_True == field);
    Py_DECREF(field);
  }
  {  // door_close_signal
    PyObject * field = PyObject_GetAttrString(_pymsg, "door_close_signal");
    if (!field) {
      return false;
    }
    assert(PyBool_Check(field));
    ros_message->door_close_signal = (Py_True == field);
    Py_DECREF(field);
  }
  {  // source_floor_control_signal
    PyObject * field = PyObject_GetAttrString(_pymsg, "source_floor_control_signal");
    if (!field) {
      return false;
    }
    assert(PyBool_Check(field));
    ros_message->source_floor_control_signal = (Py_True == field);
    Py_DECREF(field);
  }
  {  // target_floor_control_signal
    PyObject * field = PyObject_GetAttrString(_pymsg, "target_floor_control_signal");
    if (!field) {
      return false;
    }
    assert(PyBool_Check(field));
    ros_message->target_floor_control_signal = (Py_True == field);
    Py_DECREF(field);
  }
  {  // source_floor
    PyObject * field = PyObject_GetAttrString(_pymsg, "source_floor");
    if (!field) {
      return false;
    }
    assert(PyLong_Check(field));
    ros_message->source_floor = PyLong_AsLongLong(field);
    Py_DECREF(field);
  }
  {  // target_floor
    PyObject * field = PyObject_GetAttrString(_pymsg, "target_floor");
    if (!field) {
      return false;
    }
    assert(PyLong_Check(field));
    ros_message->target_floor = PyLong_AsLongLong(field);
    Py_DECREF(field);
  }
  {  // departure_acceleration
    PyObject * field = PyObject_GetAttrString(_pymsg, "departure_acceleration");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->departure_acceleration = PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // arrival_acceleration
    PyObject * field = PyObject_GetAttrString(_pymsg, "arrival_acceleration");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->arrival_acceleration = PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }
  {  // target_velocity
    PyObject * field = PyObject_GetAttrString(_pymsg, "target_velocity");
    if (!field) {
      return false;
    }
    assert(PyFloat_Check(field));
    ros_message->target_velocity = PyFloat_AS_DOUBLE(field);
    Py_DECREF(field);
  }

  return true;
}

ROSIDL_GENERATOR_C_EXPORT
PyObject * morai_msgs__msg__elevator_ctrl_cmd__convert_to_py(void * raw_ros_message)
{
  /* NOTE(esteve): Call constructor of ElevatorCtrlCmd */
  PyObject * _pymessage = NULL;
  {
    PyObject * pymessage_module = PyImport_ImportModule("morai_msgs.msg._elevator_ctrl_cmd");
    assert(pymessage_module);
    PyObject * pymessage_class = PyObject_GetAttrString(pymessage_module, "ElevatorCtrlCmd");
    assert(pymessage_class);
    Py_DECREF(pymessage_module);
    _pymessage = PyObject_CallObject(pymessage_class, NULL);
    Py_DECREF(pymessage_class);
    if (!_pymessage) {
      return NULL;
    }
  }
  morai_msgs__msg__ElevatorCtrlCmd * ros_message = (morai_msgs__msg__ElevatorCtrlCmd *)raw_ros_message;
  {  // header
    PyObject * field = NULL;
    field = std_msgs__msg__header__convert_to_py(&ros_message->header);
    if (!field) {
      return NULL;
    }
    {
      int rc = PyObject_SetAttrString(_pymessage, "header", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // ev_id
    PyObject * field = NULL;
    field = PyLong_FromLongLong(ros_message->ev_id);
    {
      int rc = PyObject_SetAttrString(_pymessage, "ev_id", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // door_open_signal
    PyObject * field = NULL;
    field = PyBool_FromLong(ros_message->door_open_signal ? 1 : 0);
    {
      int rc = PyObject_SetAttrString(_pymessage, "door_open_signal", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // door_close_signal
    PyObject * field = NULL;
    field = PyBool_FromLong(ros_message->door_close_signal ? 1 : 0);
    {
      int rc = PyObject_SetAttrString(_pymessage, "door_close_signal", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // source_floor_control_signal
    PyObject * field = NULL;
    field = PyBool_FromLong(ros_message->source_floor_control_signal ? 1 : 0);
    {
      int rc = PyObject_SetAttrString(_pymessage, "source_floor_control_signal", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // target_floor_control_signal
    PyObject * field = NULL;
    field = PyBool_FromLong(ros_message->target_floor_control_signal ? 1 : 0);
    {
      int rc = PyObject_SetAttrString(_pymessage, "target_floor_control_signal", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // source_floor
    PyObject * field = NULL;
    field = PyLong_FromLongLong(ros_message->source_floor);
    {
      int rc = PyObject_SetAttrString(_pymessage, "source_floor", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // target_floor
    PyObject * field = NULL;
    field = PyLong_FromLongLong(ros_message->target_floor);
    {
      int rc = PyObject_SetAttrString(_pymessage, "target_floor", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // departure_acceleration
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->departure_acceleration);
    {
      int rc = PyObject_SetAttrString(_pymessage, "departure_acceleration", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // arrival_acceleration
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->arrival_acceleration);
    {
      int rc = PyObject_SetAttrString(_pymessage, "arrival_acceleration", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }
  {  // target_velocity
    PyObject * field = NULL;
    field = PyFloat_FromDouble(ros_message->target_velocity);
    {
      int rc = PyObject_SetAttrString(_pymessage, "target_velocity", field);
      Py_DECREF(field);
      if (rc) {
        return NULL;
      }
    }
  }

  // ownership of _pymessage is transferred to the caller
  return _pymessage;
}
