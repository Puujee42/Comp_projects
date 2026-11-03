(define (domain logistics)
  (:requirements :strips :typing)
  (:types
    city - object
    location physobj - object
    airport - location
    vehicle package - physobj
    truck airplane - vehicle
  )

  (:predicates
    (in-city ?loc - location ?c - city)
    (at ?obj - physobj ?loc - location)
    (in ?pkg - package ?veh - vehicle)
  )

  (:action load-truck
    :parameters (?pkg - package ?truck - truck ?loc - location)
    :precondition (and (at ?truck ?loc) (at ?pkg ?loc))
    :effect (and (not (at ?pkg ?loc)) (in ?pkg ?truck)))

  (:action unload-truck
    :parameters (?pkg - package ?truck - truck ?loc - location)
    :precondition (and (at ?truck ?loc) (in ?pkg ?truck))
    :effect (and (not (in ?pkg ?truck)) (at ?pkg ?loc)))

  (:action drive-truck
    :parameters (?truck - truck ?from - location ?to - location ?c - city)
    :precondition (and (at ?truck ?from) (in-city ?from ?c) (in-city ?to ?c))
    :effect (and (not (at ?truck ?from)) (at ?truck ?to)))

  (:action load-airplane
    :parameters (?pkg - package ?plane - airplane ?loc - location)
    :precondition (and (at ?plane ?loc) (at ?pkg ?loc))
    :effect (and (not (at ?pkg ?loc)) (in ?pkg ?plane)))

  (:action unload-airplane
    :parameters (?pkg - package ?plane - airplane ?loc - location)
    :precondition (and (at ?plane ?loc) (in ?pkg ?plane))
    :effect (and (not (in ?pkg ?plane)) (at ?pkg ?loc)))

  (:action fly-airplane
    :parameters (?plane - airplane ?from - airport ?to - airport)
    :precondition (and (at ?plane ?from))
    :effect (and (not (at ?plane ?from)) (at ?plane ?to)))
)
