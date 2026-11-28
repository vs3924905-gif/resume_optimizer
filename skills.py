import re
# canonical name -> alias regex (case-insensitive)
SKILLS={
'Java':r'java(?!\s*script)(?!-script)','JavaScript':r'java[\s-]?script|js(?=\b)','TypeScript':r'type\s?script','Python':r'python','C#':r'c\s?#','C++':r'c\+\+','PHP':r'php','Perl':r'perl','Ruby':r'ruby','Clojure':r'clojure','Golang':r'golang|go(?=\s*(,|or\b|/))','Scala':r'scala','Kotlin':r'kotlin','Swift':r'swift',
'SQL':r'sql|t-sql|pl/sql','MySQL':r'my\s?sql','PostgreSQL':r'postgre(s|sql)?','MS SQL Server':r'ms\s?sql|sql\s?server','Oracle':r'oracle','MongoDB':r'mongo(\s?db)?','Redis':r'redis','MariaDB':r'maria\s?db','NoSQL':r'no\s?sql','Elasticsearch':r'elastic\s?search',
'.NET':r'(dot\s?net|\.net)(\s?core|\s?framework)?|asp\.net','ASP.NET':r'asp\.net','MVC':r'mvc','WCF':r'wcf','Angular':r'angular(\s?js)?','React':r'react(\.?js)?(?!ive)','Vue.js':r'vue(\.?js)?|view\.js','jQuery':r'jquery','Node.js':r'node(\.?js)','HTML':r'html5?','CSS':r'css3?','Bootstrap':r'bootstrap3?','Django':r'django','Flask':r'flask','Spring':r'spring(\s?boot|\s?mvc)?','Hibernate':r'hibernate','Drupal':r'drupal','LAMP':r'lamp',
'REST':r'rest(ful)?(\s?apis?|\s?web)|restful|REST','Web Services':r'web[\s-]services?','SOAP':r'soap','Microservices':r'micro[\s-]?services?','JSON':r'json','HTTPS':r'https','PKI':r'pki','Kerberos':r'kerberos','Security':r'security','Single Sign-On':r'single sign[\s-]?on|sso',
'AWS':r'aws|amazon web services','EC2':r'ec2','S3':r's3','AWS Lambda':r'lambda','Azure':r'azure','Docker':r'docker','Kubernetes':r'kubernetes|k8s','RabbitMQ':r'rabbit\s?mq','Kafka':r'kafka',
'Linux':r'linux','Unix':r'unix','Windows':r'windows','Shell Scripting':r'shell script(ing|s)?|bash',
'Git':r'git(hub|lab)?','TFS':r'tfs|team foundation','SVN':r'svn|subversion','Maven':r'maven','Jenkins':r'jenkins','Continuous Integration':r'continuous integration|ci/cd','JUnit':r'junit','Unit Testing':r'unit[\s-]test(s|ing)?','TDD':r'tdd|test[\s-]driven','Selenium':r'selenium',
'Visual Studio':r'visual studio','Eclipse':r'eclipse','IntelliJ IDEA':r'intellij','Apache':r'apache','Tomcat':r'tomcat','WebLogic':r'web\s?logic',
'Agile':r'agile','Scrum':r'scrum','SDLC':r'sdlc|software development life[\s-]?cycle','OOP':r'oop|object[\s-]oriented','Design Patterns':r'design patterns?','SOLID':r'SOLID','Multithreading':r'multi[\s-]?thread(ing|ed)',
'Debugging':r'debug(ging)?','HubSpot':r'hubspot','Machine Learning':r'machine learning','Data Structures':r'data structures?','Algorithms':r'algorithms?'}
CASE={'SOLID'}
PAT={k:re.compile(r'(?<![A-Za-z0-9])(?:'+v+r')(?![A-Za-z0-9+#])',0 if k in CASE else re.I) for k,v in SKILLS.items()}
# 'rest' as an ordinary English word must not count
PAT['REST']=re.compile(r'(?<![A-Za-z0-9])(?:REST(?:ful)?|(?i:restful)|(?i:rest\s?apis?))(?![A-Za-z0-9])')
