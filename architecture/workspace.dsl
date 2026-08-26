workspace {

  model {
    Software_Developer = person "Person" "A person who uses the system" "Person"
    softwaresystem__1 = softwareSystem "Software System" {
      description "A software system"
      tags "Software System"
      softwaresystem__1__container = container "Frontend" {
        tags "Container"
      }
      softwaresystem__1__container__1 = container "Application" {
        tags "Application"
      }
      softwaresystem__1__container__2 = container "Database" {
        tags "Database"
      }
      softwaresystem__1__container__3 = container "API" {
        tags "Api"
      }
      softwaresystem__1__container -> softwaresystem__1__container__3 "Calls" "HTTPS"
      softwaresystem__1__container__3 -> softwaresystem__1__container__1 "Uses"
      softwaresystem__1__container__1 -> softwaresystem__1__container__2 "Uses"
    }
    Software_Developer -> softwaresystem__1 "Uses"
  }

  views {
  }

}
