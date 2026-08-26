workspace "invalid architecture" "invalid architecture scenario 1" {

  model {
    Software_Developer = person "Person" "A person who uses the system" "Person"
    softwaresystem__1 = softwareSystem "Software System" {
      description "A software system"
      tags "Software System"
      softwaresystem__1__container = container "Frontend" {
        tags "ui layer" "web browser" "webapp"
      }
      softwaresystem__1__container__1 = container "Application" {
        tags "application" "service layer"
      }
      softwaresystem__1__container__2 = container "Database" {
        tags "database" "persistence layer"
      }
      softwaresystem__1__container__3 = container "API" {
        tags "api layer" "api"
      }
      softwaresystem__1__container -> softwaresystem__1__container__3 "Calls" "HTTPS"
      softwaresystem__1__container__3 -> softwaresystem__1__container__1 "Uses"
      softwaresystem__1__container__1 -> softwaresystem__1__container__2 "Uses"
      softwaresystem__1__container -> softwaresystem__1__container__2 "calls"
      softwaresystem__1__container__2 -> softwaresystem__1__container__1 "response"
      softwaresystem__1__container__1 -> softwaresystem__1__container__3 "response"
      softwaresystem__1__container__2 -> softwaresystem__1__container "response"
    }
    Software_Developer -> softwaresystem__1 "Uses"
  }

  views {
    systemLandscape "system-landscape-4045-d" {
      include *
      autoLayout tb
      title "System Landscape"
    }
    container softwaresystem__1 "container-softwaresystem-1-6026-d" {
      include *
      autoLayout tb
      title "Container View: Software System"
    }
  }

}
