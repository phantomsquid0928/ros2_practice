// generated from rosidl_generator_cpp/resource/idl__traits.hpp.em
// with input from morai_msgs:srv/ElevatorStatusSrv.idl
// generated code does not contain a copyright notice

#ifndef MORAI_MSGS__SRV__DETAIL__ELEVATOR_STATUS_SRV__TRAITS_HPP_
#define MORAI_MSGS__SRV__DETAIL__ELEVATOR_STATUS_SRV__TRAITS_HPP_

#include <stdint.h>

#include <sstream>
#include <string>
#include <type_traits>

#include "morai_msgs/srv/detail/elevator_status_srv__struct.hpp"
#include "rosidl_runtime_cpp/traits.hpp"

// Include directives for member types
// Member 'empty'
#include "std_msgs/msg/detail/empty__traits.hpp"

namespace morai_msgs
{

namespace srv
{

inline void to_flow_style_yaml(
  const ElevatorStatusSrv_Request & msg,
  std::ostream & out)
{
  out << "{";
  // member: empty
  {
    out << "empty: ";
    to_flow_style_yaml(msg.empty, out);
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const ElevatorStatusSrv_Request & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: empty
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "empty:\n";
    to_block_style_yaml(msg.empty, out, indentation + 2);
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const ElevatorStatusSrv_Request & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace srv

}  // namespace morai_msgs

namespace rosidl_generator_traits
{

[[deprecated("use morai_msgs::srv::to_block_style_yaml() instead")]]
inline void to_yaml(
  const morai_msgs::srv::ElevatorStatusSrv_Request & msg,
  std::ostream & out, size_t indentation = 0)
{
  morai_msgs::srv::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use morai_msgs::srv::to_yaml() instead")]]
inline std::string to_yaml(const morai_msgs::srv::ElevatorStatusSrv_Request & msg)
{
  return morai_msgs::srv::to_yaml(msg);
}

template<>
inline const char * data_type<morai_msgs::srv::ElevatorStatusSrv_Request>()
{
  return "morai_msgs::srv::ElevatorStatusSrv_Request";
}

template<>
inline const char * name<morai_msgs::srv::ElevatorStatusSrv_Request>()
{
  return "morai_msgs/srv/ElevatorStatusSrv_Request";
}

template<>
struct has_fixed_size<morai_msgs::srv::ElevatorStatusSrv_Request>
  : std::integral_constant<bool, has_fixed_size<std_msgs::msg::Empty>::value> {};

template<>
struct has_bounded_size<morai_msgs::srv::ElevatorStatusSrv_Request>
  : std::integral_constant<bool, has_bounded_size<std_msgs::msg::Empty>::value> {};

template<>
struct is_message<morai_msgs::srv::ElevatorStatusSrv_Request>
  : std::true_type {};

}  // namespace rosidl_generator_traits

// Include directives for member types
// Member 'header'
#include "std_msgs/msg/detail/header__traits.hpp"

namespace morai_msgs
{

namespace srv
{

inline void to_flow_style_yaml(
  const ElevatorStatusSrv_Response & msg,
  std::ostream & out)
{
  out << "{";
  // member: header
  {
    out << "header: ";
    to_flow_style_yaml(msg.header, out);
    out << ", ";
  }

  // member: time_stamp
  {
    if (msg.time_stamp.size() == 0) {
      out << "time_stamp: []";
    } else {
      out << "time_stamp: [";
      size_t pending_items = msg.time_stamp.size();
      for (auto item : msg.time_stamp) {
        rosidl_generator_traits::value_to_yaml(item, out);
        if (--pending_items > 0) {
          out << ", ";
        }
      }
      out << "]";
    }
    out << ", ";
  }

  // member: ev_id
  {
    if (msg.ev_id.size() == 0) {
      out << "ev_id: []";
    } else {
      out << "ev_id: [";
      size_t pending_items = msg.ev_id.size();
      for (auto item : msg.ev_id) {
        rosidl_generator_traits::value_to_yaml(item, out);
        if (--pending_items > 0) {
          out << ", ";
        }
      }
      out << "]";
    }
    out << ", ";
  }

  // member: door_status
  {
    if (msg.door_status.size() == 0) {
      out << "door_status: []";
    } else {
      out << "door_status: [";
      size_t pending_items = msg.door_status.size();
      for (auto item : msg.door_status) {
        rosidl_generator_traits::value_to_yaml(item, out);
        if (--pending_items > 0) {
          out << ", ";
        }
      }
      out << "]";
    }
    out << ", ";
  }

  // member: source_floor
  {
    if (msg.source_floor.size() == 0) {
      out << "source_floor: []";
    } else {
      out << "source_floor: [";
      size_t pending_items = msg.source_floor.size();
      for (auto item : msg.source_floor) {
        rosidl_generator_traits::value_to_yaml(item, out);
        if (--pending_items > 0) {
          out << ", ";
        }
      }
      out << "]";
    }
    out << ", ";
  }

  // member: target_floor
  {
    if (msg.target_floor.size() == 0) {
      out << "target_floor: []";
    } else {
      out << "target_floor: [";
      size_t pending_items = msg.target_floor.size();
      for (auto item : msg.target_floor) {
        rosidl_generator_traits::value_to_yaml(item, out);
        if (--pending_items > 0) {
          out << ", ";
        }
      }
      out << "]";
    }
    out << ", ";
  }

  // member: ev_floor
  {
    if (msg.ev_floor.size() == 0) {
      out << "ev_floor: []";
    } else {
      out << "ev_floor: [";
      size_t pending_items = msg.ev_floor.size();
      for (auto item : msg.ev_floor) {
        rosidl_generator_traits::value_to_yaml(item, out);
        if (--pending_items > 0) {
          out << ", ";
        }
      }
      out << "]";
    }
    out << ", ";
  }

  // member: ev_velocity
  {
    if (msg.ev_velocity.size() == 0) {
      out << "ev_velocity: []";
    } else {
      out << "ev_velocity: [";
      size_t pending_items = msg.ev_velocity.size();
      for (auto item : msg.ev_velocity) {
        rosidl_generator_traits::value_to_yaml(item, out);
        if (--pending_items > 0) {
          out << ", ";
        }
      }
      out << "]";
    }
  }
  out << "}";
}  // NOLINT(readability/fn_size)

inline void to_block_style_yaml(
  const ElevatorStatusSrv_Response & msg,
  std::ostream & out, size_t indentation = 0)
{
  // member: header
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    out << "header:\n";
    to_block_style_yaml(msg.header, out, indentation + 2);
  }

  // member: time_stamp
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    if (msg.time_stamp.size() == 0) {
      out << "time_stamp: []\n";
    } else {
      out << "time_stamp:\n";
      for (auto item : msg.time_stamp) {
        if (indentation > 0) {
          out << std::string(indentation, ' ');
        }
        out << "- ";
        rosidl_generator_traits::value_to_yaml(item, out);
        out << "\n";
      }
    }
  }

  // member: ev_id
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    if (msg.ev_id.size() == 0) {
      out << "ev_id: []\n";
    } else {
      out << "ev_id:\n";
      for (auto item : msg.ev_id) {
        if (indentation > 0) {
          out << std::string(indentation, ' ');
        }
        out << "- ";
        rosidl_generator_traits::value_to_yaml(item, out);
        out << "\n";
      }
    }
  }

  // member: door_status
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    if (msg.door_status.size() == 0) {
      out << "door_status: []\n";
    } else {
      out << "door_status:\n";
      for (auto item : msg.door_status) {
        if (indentation > 0) {
          out << std::string(indentation, ' ');
        }
        out << "- ";
        rosidl_generator_traits::value_to_yaml(item, out);
        out << "\n";
      }
    }
  }

  // member: source_floor
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    if (msg.source_floor.size() == 0) {
      out << "source_floor: []\n";
    } else {
      out << "source_floor:\n";
      for (auto item : msg.source_floor) {
        if (indentation > 0) {
          out << std::string(indentation, ' ');
        }
        out << "- ";
        rosidl_generator_traits::value_to_yaml(item, out);
        out << "\n";
      }
    }
  }

  // member: target_floor
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    if (msg.target_floor.size() == 0) {
      out << "target_floor: []\n";
    } else {
      out << "target_floor:\n";
      for (auto item : msg.target_floor) {
        if (indentation > 0) {
          out << std::string(indentation, ' ');
        }
        out << "- ";
        rosidl_generator_traits::value_to_yaml(item, out);
        out << "\n";
      }
    }
  }

  // member: ev_floor
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    if (msg.ev_floor.size() == 0) {
      out << "ev_floor: []\n";
    } else {
      out << "ev_floor:\n";
      for (auto item : msg.ev_floor) {
        if (indentation > 0) {
          out << std::string(indentation, ' ');
        }
        out << "- ";
        rosidl_generator_traits::value_to_yaml(item, out);
        out << "\n";
      }
    }
  }

  // member: ev_velocity
  {
    if (indentation > 0) {
      out << std::string(indentation, ' ');
    }
    if (msg.ev_velocity.size() == 0) {
      out << "ev_velocity: []\n";
    } else {
      out << "ev_velocity:\n";
      for (auto item : msg.ev_velocity) {
        if (indentation > 0) {
          out << std::string(indentation, ' ');
        }
        out << "- ";
        rosidl_generator_traits::value_to_yaml(item, out);
        out << "\n";
      }
    }
  }
}  // NOLINT(readability/fn_size)

inline std::string to_yaml(const ElevatorStatusSrv_Response & msg, bool use_flow_style = false)
{
  std::ostringstream out;
  if (use_flow_style) {
    to_flow_style_yaml(msg, out);
  } else {
    to_block_style_yaml(msg, out);
  }
  return out.str();
}

}  // namespace srv

}  // namespace morai_msgs

namespace rosidl_generator_traits
{

[[deprecated("use morai_msgs::srv::to_block_style_yaml() instead")]]
inline void to_yaml(
  const morai_msgs::srv::ElevatorStatusSrv_Response & msg,
  std::ostream & out, size_t indentation = 0)
{
  morai_msgs::srv::to_block_style_yaml(msg, out, indentation);
}

[[deprecated("use morai_msgs::srv::to_yaml() instead")]]
inline std::string to_yaml(const morai_msgs::srv::ElevatorStatusSrv_Response & msg)
{
  return morai_msgs::srv::to_yaml(msg);
}

template<>
inline const char * data_type<morai_msgs::srv::ElevatorStatusSrv_Response>()
{
  return "morai_msgs::srv::ElevatorStatusSrv_Response";
}

template<>
inline const char * name<morai_msgs::srv::ElevatorStatusSrv_Response>()
{
  return "morai_msgs/srv/ElevatorStatusSrv_Response";
}

template<>
struct has_fixed_size<morai_msgs::srv::ElevatorStatusSrv_Response>
  : std::integral_constant<bool, false> {};

template<>
struct has_bounded_size<morai_msgs::srv::ElevatorStatusSrv_Response>
  : std::integral_constant<bool, false> {};

template<>
struct is_message<morai_msgs::srv::ElevatorStatusSrv_Response>
  : std::true_type {};

}  // namespace rosidl_generator_traits

namespace rosidl_generator_traits
{

template<>
inline const char * data_type<morai_msgs::srv::ElevatorStatusSrv>()
{
  return "morai_msgs::srv::ElevatorStatusSrv";
}

template<>
inline const char * name<morai_msgs::srv::ElevatorStatusSrv>()
{
  return "morai_msgs/srv/ElevatorStatusSrv";
}

template<>
struct has_fixed_size<morai_msgs::srv::ElevatorStatusSrv>
  : std::integral_constant<
    bool,
    has_fixed_size<morai_msgs::srv::ElevatorStatusSrv_Request>::value &&
    has_fixed_size<morai_msgs::srv::ElevatorStatusSrv_Response>::value
  >
{
};

template<>
struct has_bounded_size<morai_msgs::srv::ElevatorStatusSrv>
  : std::integral_constant<
    bool,
    has_bounded_size<morai_msgs::srv::ElevatorStatusSrv_Request>::value &&
    has_bounded_size<morai_msgs::srv::ElevatorStatusSrv_Response>::value
  >
{
};

template<>
struct is_service<morai_msgs::srv::ElevatorStatusSrv>
  : std::true_type
{
};

template<>
struct is_service_request<morai_msgs::srv::ElevatorStatusSrv_Request>
  : std::true_type
{
};

template<>
struct is_service_response<morai_msgs::srv::ElevatorStatusSrv_Response>
  : std::true_type
{
};

}  // namespace rosidl_generator_traits

#endif  // MORAI_MSGS__SRV__DETAIL__ELEVATOR_STATUS_SRV__TRAITS_HPP_
